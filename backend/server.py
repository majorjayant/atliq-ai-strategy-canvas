"""Strategy Canvas Generator — FastAPI application.

Includes REST API, WebSocket endpoint, authentication, templates, and export.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Depends, Request
from fastapi.responses import Response
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import uuid
import json
import glob
from datetime import datetime, timezone

from pydantic import BaseModel, Field
from models import (
    StatusCheck, StatusCheckCreate, ParseRequest, AIParseRequest,
    CanvasCreate, Canvas, CanvasLayoutUpdate,
    CanvasStateCreate, CanvasState, ParserFeedback, TemplateResponse,
    UserRegister, UserLogin, UserResponse, TokenResponse,
    AdminUserCreate, AdminUserUpdate,
    validate_field_id,
)
from auth import (
    hash_password, verify_password, create_access_token, decode_token,
    get_current_user, get_current_user_optional, require_superadmin,
)
from parser import parse_questionnaire, StrategyCanvasParser
from ws_manager import manager, sanitize_field_id

# ─── Configuration ───

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Validate required env vars
_mongo_url = os.environ.get('MONGO_URL')
_db_name = os.environ.get('DB_NAME')
if not _mongo_url:
    raise SystemExit("ERROR: MONGO_URL environment variable is required")
if not _db_name:
    raise SystemExit("ERROR: DB_NAME environment variable is required")

# Configure logging early
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# MongoDB connection
client = AsyncIOMotorClient(_mongo_url)
db = client[_db_name]

# Super admin configuration — no defaults for credentials
SUPERADMIN_EMAIL = os.environ.get("SUPERADMIN_EMAIL", "")
SUPERADMIN_PASSWORD = os.environ.get("SUPERADMIN_PASSWORD", "")
SUPERADMIN_NAME = os.environ.get("SUPERADMIN_NAME", "Super Admin")


# ─── Lifespan (replaces deprecated on_event) ───

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Strategy Canvas Generator starting up")
    # Create indexes
    try:
        await db.users.create_index("email", unique=True)
        await db.canvases.create_index("owner_id")
        await db.canvas_states.create_index("canvas_id")
    except Exception as e:
        logger.warning(f"Index creation note: {e}")

    # Seed super admin if not exists
    if not SUPERADMIN_EMAIL or not SUPERADMIN_PASSWORD:
        logger.warning(
            "SUPERADMIN_EMAIL and SUPERADMIN_PASSWORD not set. "
            "No super admin will be seeded. Set these env vars for first-time setup."
        )
    else:
        try:
            existing_admin = await db.users.find_one({"email": SUPERADMIN_EMAIL.lower()})
            if not existing_admin:
                admin_doc = {
                    "id": str(uuid.uuid4()),
                    "email": SUPERADMIN_EMAIL.lower(),
                    "name": SUPERADMIN_NAME,
                    "role": "superadmin",
                    "password_hash": hash_password(SUPERADMIN_PASSWORD),
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
                await db.users.insert_one(admin_doc)
                logger.info(f"Super admin seeded: {SUPERADMIN_EMAIL}")
            else:
                # Ensure existing admin has superadmin role
                if existing_admin.get("role") != "superadmin":
                    await db.users.update_one(
                        {"email": SUPERADMIN_EMAIL.lower()},
                        {"$set": {"role": "superadmin"}}
                    )
                    logger.info(f"Upgraded {SUPERADMIN_EMAIL} to superadmin role")
        except Exception as e:
            logger.error(f"Super admin seed error: {e}")

    yield
    client.close()
    logger.info("Strategy Canvas Generator shut down")


# ─── App & Router ───

app = FastAPI(lifespan=lifespan)
api_router = APIRouter(prefix="/api")

# ─── Rate Limiting ───

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


# ─── Load Templates ───

def _load_templates() -> Dict[str, Any]:
    templates = {}
    template_dir = ROOT_DIR / 'templates'
    if template_dir.exists():
        for fpath in sorted(template_dir.glob('*.json')):
            try:
                with open(fpath, 'r') as f:
                    tpl = json.load(f)
                templates[tpl['id']] = tpl
            except Exception as e:
                logger.error(f"Failed to load template {fpath}: {e}")
    return templates


TEMPLATES = _load_templates()


# ─── Auth Endpoints ───

@api_router.post("/auth/login", response_model=TokenResponse)
async def login(data: UserLogin):
    """Log in with email and password."""
    user = await db.users.find_one({"email": data.email.lower()}, {"_id": 0})
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    role = user.get("role", "user")
    token = create_access_token(user["id"], user["email"], role)
    created = user.get("created_at", datetime.now(timezone.utc).isoformat())
    if isinstance(created, str):
        created = datetime.fromisoformat(created)
    return TokenResponse(
        access_token=token,
        user=UserResponse(
            id=user["id"], email=user["email"],
            name=user.get("name", ""), role=role, created_at=created,
        ),
    )


@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user."""
    user = await db.users.find_one({"id": current_user["id"]}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    created = user.get("created_at", datetime.now(timezone.utc).isoformat())
    if isinstance(created, str):
        created = datetime.fromisoformat(created)
    return UserResponse(
        id=user["id"], email=user["email"],
        name=user.get("name", ""), role=user.get("role", "user"),
        created_at=created,
    )


# ─── Admin: User Management ───

@api_router.get("/admin/users")
async def admin_list_users(admin: dict = Depends(require_superadmin)):
    """List all users. Super admin only."""
    users = await db.users.find({}, {"_id": 0, "password_hash": 0}).sort("created_at", -1).to_list(500)
    for u in users:
        if isinstance(u.get("created_at"), str):
            u["created_at"] = datetime.fromisoformat(u["created_at"])
    return users


@api_router.post("/admin/users", response_model=UserResponse)
async def admin_create_user(data: AdminUserCreate, admin: dict = Depends(require_superadmin)):
    """Create a new user. Super admin only."""
    existing = await db.users.find_one({"email": data.email.lower()})
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user_id = str(uuid.uuid4())
    user_doc = {
        "id": user_id,
        "email": data.email.lower(),
        "name": data.name,
        "role": data.role,
        "password_hash": hash_password(data.password),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.users.insert_one(user_doc)
    logger.info(f"Admin created user: {data.email} (role={data.role})")

    return UserResponse(
        id=user_id, email=data.email.lower(),
        name=data.name, role=data.role,
        created_at=datetime.now(timezone.utc),
    )


@api_router.put("/admin/users/{user_id}", response_model=UserResponse)
async def admin_update_user(user_id: str, data: AdminUserUpdate, admin: dict = Depends(require_superadmin)):
    """Update a user. Super admin only."""
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    update_fields = {}
    if data.name is not None:
        update_fields["name"] = data.name
    if data.email is not None:
        # Check for duplicate email
        dup = await db.users.find_one({"email": data.email.lower(), "id": {"$ne": user_id}})
        if dup:
            raise HTTPException(status_code=409, detail="Email already in use")
        update_fields["email"] = data.email.lower()
    if data.password is not None:
        update_fields["password_hash"] = hash_password(data.password)
    if data.role is not None:
        update_fields["role"] = data.role

    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields to update")

    await db.users.update_one({"id": user_id}, {"$set": update_fields})
    updated = await db.users.find_one({"id": user_id}, {"_id": 0})
    created = updated.get("created_at", datetime.now(timezone.utc).isoformat())
    if isinstance(created, str):
        created = datetime.fromisoformat(created)

    logger.info(f"Admin updated user: {user_id}")
    return UserResponse(
        id=updated["id"], email=updated["email"],
        name=updated.get("name", ""), role=updated.get("role", "user"),
        created_at=created,
    )


@api_router.delete("/admin/users/{user_id}")
async def admin_delete_user(user_id: str, admin: dict = Depends(require_superadmin)):
    """Delete a user. Super admin only. Cannot delete yourself."""
    if user_id == admin["id"]:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")

    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    await db.users.delete_one({"id": user_id})
    logger.info(f"Admin deleted user: {user_id} ({user.get('email')})")
    return {"success": True, "message": f"User {user.get('email')} deleted"}


# ─── Root ───

@api_router.get("/")
async def root():
    return {"message": "Strategy Canvas Engine API"}


# ─── Parser Endpoints ───

@api_router.post("/parse")
@limiter.limit("30/minute")
async def parse_text(request: Request, data: ParseRequest):
    """Parse raw questionnaire text into structured JSON config, using learned rules."""
    try:
        learned_rules = await db.parser_rules.find_one({"type": "learned"}, {"_id": 0})
        config = parse_questionnaire(data.raw_text, learned_rules=learned_rules)
        config['clientName'] = data.client_name
        return {"success": True, "config": config}
    except Exception as e:
        logger.error(f"Parse error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Parsing failed: {str(e)}")


@api_router.post("/parse/ai")
@limiter.limit("10/minute")
async def parse_text_ai(request: Request, data: AIParseRequest):
    """Parse raw text using Claude AI orchestrator (Analyst-Cartographer-Strategist)."""
    from ai_config import get_ai_enabled

    if not get_ai_enabled():
        raise HTTPException(status_code=503, detail="AI parsing is disabled")

    try:
        from ai_orchestrator import ai_parse

        result = await ai_parse(
            raw_text=data.raw_text,
            client_name=data.client_name or "Generated Canvas",
            model=data.ai_model,
            temperature=data.temperature,
        )

        # Store generation metadata for observability
        await db.ai_generations.insert_one({
            "client_name": data.client_name,
            "ai_metadata": result["ai_metadata"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        response_data = {
            "success": True,
            "config": result["config"],
            "ai_metadata": result["ai_metadata"],
        }
        if "audit" in result:
            response_data["audit"] = result["audit"]
        return response_data
    except ValueError as e:
        logger.error(f"AI parse error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"AI parse unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="AI parsing failed")


@api_router.post("/parser/feedback")
async def submit_parser_feedback(feedback: ParserFeedback):
    """Self-learning: Store corrections to improve future parsing."""
    try:
        parser = StrategyCanvasParser()
        learned = parser.generate_feedback(feedback.canvas_id, feedback.corrections)

        existing = await db.parser_rules.find_one({"type": "learned"}, {"_id": 0})
        if existing:
            for key in ['component_overrides', 'icon_overrides']:
                if key in learned and key in existing:
                    # Limit learned rules to prevent unbounded growth
                    if len(existing[key]) < 500:
                        existing[key].update(learned[key])
                elif key in learned:
                    existing[key] = learned[key]
            existing.pop('_id', None)
            await db.parser_rules.update_one(
                {"type": "learned"},
                {"$set": existing}
            )
        else:
            learned['type'] = 'learned'
            await db.parser_rules.insert_one(learned)

        corrections_safe = [dict(c) for c in feedback.corrections]
        await db.parser_feedback_log.insert_one({
            "canvas_id": feedback.canvas_id,
            "corrections": corrections_safe,
            "learned": learned,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        logger.info(f"Parser learned from {len(feedback.corrections)} corrections for canvas {feedback.canvas_id}")
        return {"success": True, "learned_rules": learned}
    except Exception as e:
        logger.error(f"Feedback error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process feedback")


@api_router.get("/parser/rules")
async def get_parser_rules():
    """Get current learned parser rules."""
    rules = await db.parser_rules.find_one({"type": "learned"}, {"_id": 0})
    return rules or {"type": "learned", "component_overrides": {}, "icon_overrides": {}}


# ─── Canvas CRUD ───

@api_router.get("/canvases")
async def list_canvases(current_user: dict = Depends(get_current_user)):
    """List canvases. Superadmin sees all; regular users see only their own."""
    if current_user.get("role") == "superadmin":
        query = {}
    else:
        query = {"owner_id": current_user["id"]}

    canvases = await db.canvases.find(query, {"_id": 0}).sort("created_at", -1).to_list(100)

    for canvas in canvases:
        if isinstance(canvas.get('created_at'), str):
            canvas['created_at'] = datetime.fromisoformat(canvas['created_at'])
        if isinstance(canvas.get('updated_at'), str):
            canvas['updated_at'] = datetime.fromisoformat(canvas['updated_at'])

    return canvases


@api_router.post("/canvases", response_model=Canvas)
async def create_canvas(canvas_data: CanvasCreate, current_user: dict = Depends(get_current_user)):
    """Create a new canvas. Requires login."""
    try:
        section_count = len(canvas_data.config.get('sections', []))
        question_count = sum(
            len(s.get('questions', []))
            for s in canvas_data.config.get('sections', [])
        )

        canvas = Canvas(
            client_name=canvas_data.client_name,
            config=canvas_data.config,
            owner_id=current_user["id"],
            section_count=section_count,
            question_count=question_count,
        )

        doc = canvas.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        doc['updated_at'] = doc['updated_at'].isoformat()

        await db.canvases.insert_one(doc)
        logger.info(f"Canvas created: {canvas.id} - {canvas.client_name}")
        return canvas
    except Exception as e:
        logger.error(f"Create canvas error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create canvas")


@api_router.get("/canvases/{canvas_id}")
@limiter.limit("60/minute")
async def get_canvas(request: Request, canvas_id: str):
    """Get a specific canvas by ID. Public — clients access via shared link."""
    try:
        canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0})
        if not canvas:
            raise HTTPException(status_code=404, detail="Canvas not found")

        if isinstance(canvas.get('created_at'), str):
            canvas['created_at'] = datetime.fromisoformat(canvas['created_at'])
        if isinstance(canvas.get('updated_at'), str):
            canvas['updated_at'] = datetime.fromisoformat(canvas['updated_at'])

        return canvas
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get canvas error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get canvas")


@api_router.delete("/canvases/{canvas_id}")
async def delete_canvas(canvas_id: str, current_user: dict = Depends(get_current_user)):
    """Delete a canvas. Superadmin can delete any; regular users only their own."""
    try:
        canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0, "owner_id": 1})
        if not canvas:
            raise HTTPException(status_code=404, detail="Canvas not found")

        # Superadmin can delete any canvas; otherwise only owner
        if current_user.get("role") != "superadmin" and canvas.get("owner_id") != current_user["id"]:
            raise HTTPException(status_code=403, detail="Not authorized to delete this canvas")

        await db.canvases.delete_one({"id": canvas_id})
        await db.canvas_states.delete_many({"canvas_id": canvas_id})

        logger.info(f"Canvas deleted: {canvas_id}")
        return {"success": True, "message": "Canvas deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete canvas error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete canvas")


@api_router.put("/canvases/{canvas_id}/layout")
async def update_canvas_layout(
    canvas_id: str,
    layout_data: CanvasLayoutUpdate,
    current_user: dict = Depends(get_current_user),
):
    """Update spatial layout positions for a canvas."""
    try:
        canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0})
        if not canvas:
            raise HTTPException(status_code=404, detail="Canvas not found")

        # Owner or superadmin
        if current_user.get("role") != "superadmin" and canvas.get("owner_id") != current_user["id"]:
            raise HTTPException(status_code=403, detail="Not authorized")

        config = canvas.get("config", {})
        sections = config.get("sections", [])

        # Apply layout updates to matching sections
        for section in sections:
            sid = section.get("id")
            if sid and sid in layout_data.sections:
                section["layout"] = layout_data.sections[sid]

        # Apply question layout updates if provided
        if layout_data.questions:
            for section in sections:
                for q in section.get("questions", []):
                    qid = q.get("id")
                    if qid and qid in layout_data.questions:
                        q["layout"] = layout_data.questions[qid]

        await db.canvases.update_one(
            {"id": canvas_id},
            {"$set": {
                "config": config,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }},
        )

        logger.info(f"Canvas layout updated: {canvas_id}")
        return {"success": True, "message": "Layout updated"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update layout error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to update layout")


@api_router.get("/canvases/{canvas_id}/responses")
async def get_canvas_responses(canvas_id: str):
    """Get all responses for a specific canvas."""
    try:
        responses = await db.canvas_states.find(
            {"canvas_id": canvas_id}, {"_id": 0}
        ).to_list(1000)

        for response in responses:
            if isinstance(response.get('updated_at'), str):
                response['updated_at'] = datetime.fromisoformat(response['updated_at'])

        return responses
    except Exception as e:
        logger.error(f"Get responses error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get responses")


# ─── Canvas State ───

@api_router.get("/canvas/config")
async def get_canvas_config():
    """Get the default canvas configuration (deprecated)."""
    try:
        config_path = ROOT_DIR / 'canvas_config.json'
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except Exception as e:
        logger.error(f"Config load error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load canvas config")


@api_router.post("/canvas/deploy")
async def deploy_canvas(config: Dict[str, Any], current_user: dict = Depends(get_current_user)):
    """Deploy a new canvas configuration. Requires login."""
    try:
        section_count = len(config.get('sections', []))
        question_count = sum(
            len(s.get('questions', []))
            for s in config.get('sections', [])
        )

        canvas = Canvas(
            client_name=config.get('clientName', 'Generated Canvas'),
            config=config,
            owner_id=current_user["id"],
            section_count=section_count,
            question_count=question_count,
        )

        doc = canvas.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        doc['updated_at'] = doc['updated_at'].isoformat()

        await db.canvases.insert_one(doc)

        comp_types_used = {}
        for section in config.get('sections', []):
            for q in section.get('questions', []):
                ct = q.get('componentType', 'textarea')
                comp_types_used[ct] = comp_types_used.get(ct, 0) + 1

        await db.parser_learning_log.insert_one({
            "canvas_id": canvas.id,
            "client_name": canvas.client_name,
            "section_count": section_count,
            "question_count": question_count,
            "component_types_used": comp_types_used,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        logger.info(f"Canvas deployed: {canvas.id} - {canvas.client_name}")
        return {"success": True, "message": "Canvas deployed successfully", "canvas_id": canvas.id}
    except Exception as e:
        logger.error(f"Deploy error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to deploy canvas")


@api_router.post("/canvases/{canvas_id}/online")
async def mark_canvas_online(canvas_id: str):
    """Mark canvas as online."""
    try:
        await db.canvases.update_one(
            {"id": canvas_id},
            {"$set": {
                "is_online": True,
                "last_activity": datetime.now(timezone.utc).isoformat()
            }}
        )
        return {"success": True}
    except Exception as e:
        logger.error(f"Mark online error: {str(e)}")
        return {"success": False}


@api_router.post("/canvases/{canvas_id}/offline")
async def mark_canvas_offline(canvas_id: str):
    """Mark canvas as offline."""
    try:
        await db.canvases.update_one(
            {"id": canvas_id},
            {"$set": {"is_online": False}}
        )
        return {"success": True}
    except Exception as e:
        logger.error(f"Mark offline error: {str(e)}")
        return {"success": False}


@api_router.post("/canvas/save", response_model=CanvasState)
async def save_canvas_state(state: CanvasStateCreate):
    """Save canvas state to database."""
    try:
        existing = await db.canvas_states.find_one(
            {"canvas_id": state.canvas_id}, {"_id": 0}
        )

        total_questions = len(state.answers)
        answered = sum(
            1 for v in state.answers.values()
            if v and (not isinstance(v, list) or len(v) > 0)
        )
        completion_pct = round((answered / total_questions * 100)) if total_questions > 0 else 0

        if existing:
            update_data = {
                "answers": state.answers,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            await db.canvas_states.update_one(
                {"canvas_id": state.canvas_id},
                {"$set": update_data}
            )
            result = await db.canvas_states.find_one(
                {"canvas_id": state.canvas_id}, {"_id": 0}
            )
        else:
            state_obj = CanvasState(
                canvas_id=state.canvas_id,
                client_name=state.client_name,
                answers=state.answers,
            )
            doc = state_obj.model_dump()
            doc['updated_at'] = doc['updated_at'].isoformat()
            await db.canvas_states.insert_one(doc)
            result = state_obj.model_dump()

        has_response = answered > 0
        await db.canvases.update_one(
            {"id": state.canvas_id},
            {"$set": {
                "has_response": has_response,
                "completion_percentage": completion_pct,
                "last_activity": datetime.now(timezone.utc).isoformat()
            }}
        )

        if isinstance(result['updated_at'], str):
            result['updated_at'] = datetime.fromisoformat(result['updated_at'])

        return result
    except Exception as e:
        logger.error(f"Save error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to save")


@api_router.get("/canvas/{canvas_id}")
async def get_canvas_state(canvas_id: str):
    """Get canvas state by ID."""
    try:
        result = await db.canvas_states.find_one(
            {"canvas_id": canvas_id}, {"_id": 0}
        )
        if not result:
            return {"canvas_id": canvas_id, "answers": {}}

        if isinstance(result.get('updated_at'), str):
            result['updated_at'] = datetime.fromisoformat(result['updated_at'])

        return result
    except Exception as e:
        logger.error(f"Get state error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get state")


# ─── Template Endpoints ───

@api_router.get("/templates", response_model=List[TemplateResponse])
async def list_templates():
    """List all available canvas templates."""
    result = []
    for tpl in TEMPLATES.values():
        sections = tpl.get("sections", [])
        result.append(TemplateResponse(
            id=tpl["id"],
            name=tpl["name"],
            description=tpl["description"],
            category=tpl.get("category", "General"),
            icon=tpl.get("icon", "FileText"),
            question_count=sum(len(s.get("questions", [])) for s in sections),
            section_count=len(sections),
        ))
    return result


@api_router.get("/templates/{template_id}")
async def get_template(template_id: str):
    """Get a specific template by ID."""
    tpl = TEMPLATES.get(template_id)
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")
    return tpl


@api_router.post("/templates/{template_id}/create")
async def create_canvas_from_template(template_id: str, current_user: dict = Depends(get_current_user)):
    """Create a new canvas from a template. Requires login."""
    tpl = TEMPLATES.get(template_id)
    if not tpl:
        raise HTTPException(status_code=404, detail="Template not found")

    config = {
        "clientName": tpl["clientName"],
        "sections": tpl["sections"],
    }

    section_count = len(config["sections"])
    question_count = sum(len(s.get("questions", [])) for s in config["sections"])

    canvas = Canvas(
        client_name=tpl["clientName"],
        config=config,
        owner_id=current_user["id"],
        section_count=section_count,
        question_count=question_count,
    )

    doc = canvas.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['updated_at'] = doc['updated_at'].isoformat()
    await db.canvases.insert_one(doc)

    logger.info(f"Canvas from template: {canvas.id} - {tpl['name']}")
    return {"success": True, "canvas_id": canvas.id, "client_name": canvas.client_name}


# ─── AI Template Generation ───

class AITemplateRequest(BaseModel):
    description: str = Field(..., min_length=3, max_length=5000)


@api_router.post("/templates/generate")
async def generate_template_ai(
    request: AITemplateRequest,
    current_user: dict = Depends(get_current_user),
):
    """Generate a canvas template from an industry description using AI."""
    from ai_config import get_ai_enabled

    if not get_ai_enabled():
        raise HTTPException(status_code=503, detail="AI features are disabled")

    try:
        from ai_templates import generate_ai_template

        result = await generate_ai_template(request.description)
        template_data = result["template"]

        # Store as a reusable template in DB
        template_doc = {
            "id": f"ai-{uuid.uuid4().hex[:8]}",
            "name": template_data["name"],
            "description": template_data["description"],
            "category": template_data["category"],
            "icon": template_data.get("icon", "Sparkles"),
            "config": template_data["config"],
            "generated_by": current_user["id"],
            "ai_generated": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        section_count = len(template_data["config"].get("sections", []))
        question_count = sum(
            len(s.get("questions", []))
            for s in template_data["config"].get("sections", [])
        )
        template_doc["section_count"] = section_count
        template_doc["question_count"] = question_count

        await db.ai_templates.insert_one(template_doc)

        logger.info(f"AI template generated: {template_doc['id']} - {template_doc['name']}")
        return {
            "success": True,
            "template": {
                "id": template_doc["id"],
                "name": template_doc["name"],
                "description": template_doc["description"],
                "category": template_doc["category"],
                "icon": template_doc["icon"],
                "section_count": section_count,
                "question_count": question_count,
                "config": template_data["config"],
            },
            "ai_metadata": result["ai_metadata"],
        }
    except ValueError as e:
        logger.error(f"AI template error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"AI template unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate template")


# ─── Analytics Endpoints ───

@api_router.get("/canvases/{canvas_id}/analytics")
async def get_canvas_analytics(canvas_id: str):
    """Get aggregate analytics for a canvas: completion by section, response distributions."""
    canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0})
    if not canvas:
        raise HTTPException(status_code=404, detail="Canvas not found")

    responses = await db.canvas_states.find(
        {"canvas_id": canvas_id}, {"_id": 0}
    ).to_list(1000)

    config = canvas.get("config", {})
    sections = config.get("sections", [])

    # Per-section completion
    section_stats = []
    for section in sections:
        questions = section.get("questions", [])
        qids = [q["id"] for q in questions]
        total_possible = len(qids) * max(len(responses), 1)
        answered_count = 0
        for resp in responses:
            answers = resp.get("answers", {})
            for qid in qids:
                v = answers.get(qid)
                if v and (not isinstance(v, list) or len(v) > 0):
                    answered_count += 1

        section_stats.append({
            "id": section["id"],
            "title": section.get("title", ""),
            "phase": section.get("phase", 0),
            "question_count": len(questions),
            "completion_pct": round(answered_count / total_possible * 100) if total_possible > 0 else 0,
        })

    # Per-question stats (distributions for choice types, skip rate)
    question_stats = []
    for section in sections:
        for q in section.get("questions", []):
            qid = q["id"]
            comp_type = q.get("componentType", "textarea")
            values = [r.get("answers", {}).get(qid) for r in responses]
            answered = [v for v in values if v and (not isinstance(v, list) or len(v) > 0)]
            skip_rate = round((1 - len(answered) / max(len(values), 1)) * 100)

            stat = {
                "id": qid,
                "label": q.get("label", ""),
                "componentType": comp_type,
                "response_count": len(answered),
                "skip_rate": skip_rate,
            }

            # Distribution for choice-based types
            if comp_type in ("radio-card", "dropdown") and answered:
                dist = {}
                for v in answered:
                    dist[str(v)] = dist.get(str(v), 0) + 1
                stat["distribution"] = dist
            elif comp_type == "multi-select" and answered:
                dist = {}
                for v in answered:
                    if isinstance(v, list):
                        for item in v:
                            dist[str(item)] = dist.get(str(item), 0) + 1
                stat["distribution"] = dist
            elif comp_type in ("slider", "likert") and answered:
                numeric = [float(v) for v in answered if v is not None]
                if numeric:
                    stat["average"] = round(sum(numeric) / len(numeric), 1)
                    stat["min"] = min(numeric)
                    stat["max"] = max(numeric)

            question_stats.append(stat)

    return {
        "canvas_id": canvas_id,
        "client_name": canvas.get("client_name", ""),
        "total_responses": len(responses),
        "overall_completion": canvas.get("completion_percentage", 0),
        "section_stats": section_stats,
        "question_stats": question_stats,
    }


# ─── Comparison Endpoint ───

@api_router.post("/canvases/compare")
async def compare_canvases(canvas_ids: List[str]):
    """Compare 2-3 canvases side-by-side. Returns aligned sections and diff data."""
    if len(canvas_ids) < 2 or len(canvas_ids) > 3:
        raise HTTPException(status_code=400, detail="Provide 2 or 3 canvas IDs")

    canvases = []
    for cid in canvas_ids:
        canvas = await db.canvases.find_one({"id": cid}, {"_id": 0})
        if not canvas:
            raise HTTPException(status_code=404, detail=f"Canvas not found: {cid}")
        state = await db.canvas_states.find_one({"canvas_id": cid}, {"_id": 0})
        answers = state.get("answers", {}) if state else {}
        canvases.append({"canvas": canvas, "answers": answers})

    # Build comparison structure
    comparison = {
        "canvases": [],
        "sections": [],
        "diffs": [],
    }

    # Canvas metadata
    for item in canvases:
        c = item["canvas"]
        comparison["canvases"].append({
            "id": c["id"],
            "client_name": c.get("client_name", ""),
            "created_at": c.get("created_at", ""),
            "completion_percentage": c.get("completion_percentage", 0),
            "question_count": c.get("question_count", 0),
        })

    # Collect all unique section titles and questions across canvases
    all_sections = {}
    for item in canvases:
        config = item["canvas"].get("config", {})
        for section in config.get("sections", []):
            title = section.get("title", "")
            if title not in all_sections:
                all_sections[title] = {
                    "title": title,
                    "phase": section.get("phase", 0),
                    "questions": {},
                }
            for q in section.get("questions", []):
                qlabel = q.get("label", "")
                if qlabel not in all_sections[title]["questions"]:
                    all_sections[title]["questions"][qlabel] = {
                        "label": qlabel,
                        "id": q["id"],
                        "componentType": q.get("componentType", "textarea"),
                    }

    # Build aligned comparison with diffs
    for title, sec_data in all_sections.items():
        section_comparison = {
            "title": title,
            "phase": sec_data["phase"],
            "questions": [],
        }

        for qlabel, q_meta in sec_data["questions"].items():
            q_comparison = {
                "label": qlabel,
                "componentType": q_meta["componentType"],
                "values": [],
                "has_diff": False,
            }

            values = []
            for item in canvases:
                # Find matching question by label
                answer = None
                config = item["canvas"].get("config", {})
                for section in config.get("sections", []):
                    for q in section.get("questions", []):
                        if q.get("label") == qlabel:
                            answer = item["answers"].get(q["id"], "")
                            break
                values.append(answer if answer else "")
                q_comparison["values"].append(answer if answer else "")

            # Detect differences
            non_empty = [str(v) for v in values if v]
            if len(set(non_empty)) > 1:
                q_comparison["has_diff"] = True
                comparison["diffs"].append({
                    "section": title,
                    "question": qlabel,
                    "values": q_comparison["values"],
                })

            section_comparison["questions"].append(q_comparison)

        comparison["sections"].append(section_comparison)

    return comparison


# ─── AI Executive Summary for Export ───

@api_router.get("/canvases/{canvas_id}/export/summary")
async def export_ai_summary(canvas_id: str):
    """Generate an AI executive summary of canvas responses."""
    from ai_config import get_ai_enabled

    if not get_ai_enabled():
        raise HTTPException(status_code=503, detail="AI features are disabled")

    canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0})
    if not canvas:
        raise HTTPException(status_code=404, detail="Canvas not found")

    state = await db.canvas_states.find_one({"canvas_id": canvas_id}, {"_id": 0})
    answers = state.get("answers", {}) if state else {}

    if not answers:
        raise HTTPException(status_code=400, detail="No responses to summarize")

    try:
        from ai_summary import generate_executive_summary

        result = await generate_executive_summary(canvas, answers)
        return {
            "success": True,
            "summary": result["summary"],
            "ai_metadata": result["ai_metadata"],
        }
    except ValueError as e:
        logger.error(f"AI summary error: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"AI summary unexpected error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate summary")


# ─── Export Endpoints ───

@api_router.get("/canvases/{canvas_id}/export/pdf")
async def export_canvas_pdf(canvas_id: str):
    """Export a canvas as PDF."""
    canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0})
    if not canvas:
        raise HTTPException(status_code=404, detail="Canvas not found")

    state = await db.canvas_states.find_one({"canvas_id": canvas_id}, {"_id": 0})
    answers = state.get("answers", {}) if state else {}

    try:
        from export import generate_pdf_bytes
        pdf_bytes = generate_pdf_bytes(canvas, answers)
        filename = f"{canvas.get('client_name', 'canvas').replace(' ', '_')}_report.pdf"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except ImportError as e:
        raise HTTPException(
            status_code=500,
            detail="PDF export requires reportlab. Install with: pip install reportlab"
        )
    except Exception as e:
        logger.error(f"PDF export error: {str(e)}")
        raise HTTPException(status_code=500, detail="PDF export failed")


@api_router.get("/canvases/{canvas_id}/export/pptx")
async def export_canvas_pptx(canvas_id: str):
    """Export a canvas as PowerPoint presentation."""
    canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0})
    if not canvas:
        raise HTTPException(status_code=404, detail="Canvas not found")

    state = await db.canvas_states.find_one({"canvas_id": canvas_id}, {"_id": 0})
    answers = state.get("answers", {}) if state else {}

    try:
        from export import generate_pptx_bytes
        pptx_bytes = generate_pptx_bytes(canvas, answers)
        filename = f"{canvas.get('client_name', 'canvas').replace(' ', '_')}_deck.pptx"
        return Response(
            content=pptx_bytes,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    except ImportError as e:
        raise HTTPException(
            status_code=500,
            detail="PPTX export requires python-pptx. Install with: pip install python-pptx"
        )
    except Exception as e:
        logger.error(f"PPTX export error: {str(e)}")
        raise HTTPException(status_code=500, detail="PPTX export failed")


# ─── Status Endpoints ───

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.status_checks.insert_one(doc)
    return status_obj


@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    return status_checks


# ─── WebSocket ───

@app.websocket("/api/ws/canvas/{canvas_id}")
async def websocket_canvas(websocket: WebSocket, canvas_id: str):
    """WebSocket endpoint for real-time collaborative canvas editing."""
    user_id = f"user-{uuid.uuid4().hex[:8]}"

    # Optional: extract auth token from query param
    token = websocket.query_params.get("token")
    auth_user_id = None
    if token:
        try:
            payload = decode_token(token)
            auth_user_id = payload.get("sub")
        except Exception:
            pass  # Anonymous access is still allowed

    # Verify canvas exists
    canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0, "id": 1})
    if not canvas:
        await websocket.close(code=4004, reason="Canvas not found")
        return

    await manager.connect(websocket, canvas_id, user_id, auth_user_id)

    await websocket.send_text(json.dumps({
        "type": "connected",
        "user_id": user_id,
    }))

    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)

            # Handle pong responses (client heartbeat reply)
            if msg.get("type") == "pong":
                continue

            if msg.get("type") == "field_update":
                field_id = msg.get("field_id", "")
                safe_field_id = sanitize_field_id(field_id)
                if safe_field_id is None:
                    logger.warning(f"Rejected invalid field_id from WS: {field_id!r}")
                    continue

                await manager.broadcast_field_update(
                    canvas_id, websocket,
                    safe_field_id, msg["value"], user_id
                )

                await db.canvas_states.update_one(
                    {"canvas_id": canvas_id},
                    {
                        "$set": {
                            f"answers.{safe_field_id}": msg["value"],
                            "updated_at": datetime.now(timezone.utc).isoformat()
                        },
                        "$setOnInsert": {
                            "id": str(uuid.uuid4()),
                            "canvas_id": canvas_id,
                            "client_name": msg.get("client_name", ""),
                        }
                    },
                    upsert=True
                )

                state_doc = await db.canvas_states.find_one(
                    {"canvas_id": canvas_id}, {"_id": 0, "answers": 1}
                )
                if state_doc:
                    answers = state_doc.get("answers", {})
                    answered = sum(
                        1 for v in answers.values()
                        if v and (not isinstance(v, list) or len(v) > 0)
                    )
                    total = len(answers)
                    pct = round((answered / total * 100)) if total > 0 else 0
                    await db.canvases.update_one(
                        {"id": canvas_id},
                        {"$set": {
                            "has_response": answered > 0,
                            "completion_percentage": pct,
                            "last_activity": datetime.now(timezone.utc).isoformat()
                        }}
                    )

            elif msg.get("type") == "typing":
                await manager.broadcast_typing(
                    canvas_id, websocket,
                    msg.get("field_id", ""), user_id
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket, canvas_id)
        await manager._broadcast_presence(canvas_id)
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        manager.disconnect(websocket, canvas_id)
        await manager._broadcast_presence(canvas_id)


# ─── Yjs WebSocket (CRDT-based collaboration) ───

@app.websocket("/api/ws/yjs/{canvas_id}")
async def websocket_yjs(websocket: WebSocket, canvas_id: str):
    """Yjs WebSocket endpoint for CRDT-based real-time collaboration."""
    canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0, "id": 1})
    if not canvas:
        await websocket.close(code=4004, reason="Canvas not found")
        return

    from yjs_server import yjs_websocket_handler
    await yjs_websocket_handler(websocket, canvas_id)


# ─── Middleware (MUST be added after router inclusion in FastAPI) ───

app.include_router(api_router)

# CORS — require explicit origins, never default to *
_cors_origins = os.environ.get('CORS_ORIGINS', '')
if _cors_origins and _cors_origins != '*':
    _allowed_origins = [o.strip() for o in _cors_origins.split(',') if o.strip()]
else:
    _allowed_origins = ["http://localhost:3000"]
    logger.warning(
        "CORS_ORIGINS not set or set to '*'. "
        "Defaulting to http://localhost:3000. Set CORS_ORIGINS explicitly for production."
    )

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=_allowed_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
