from fastapi import FastAPI, APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime, timezone
import json
from parser import parse_questionnaire, StrategyCanvasParser
from ws_manager import manager


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

# Canvas Models
class ParseRequest(BaseModel):
    raw_text: str
    client_name: Optional[str] = "Generated Canvas"

class CanvasCreate(BaseModel):
    client_name: str
    config: Dict[str, Any]

class Canvas(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    config: Dict[str, Any]
    section_count: int = 0
    question_count: int = 0
    has_response: bool = False
    completion_percentage: int = 0
    is_online: bool = False
    last_activity: Optional[datetime] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CanvasStateCreate(BaseModel):
    canvas_id: str
    client_name: str
    answers: Dict[str, Any]

class CanvasState(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    canvas_id: str
    client_name: str
    answers: Dict[str, Any]
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Strategy Canvas Engine API"}

@api_router.post("/parse")
async def parse_text(request: ParseRequest):
    """Parse raw questionnaire text into structured JSON config, using learned rules."""
    try:
        # Load learned rules from DB
        learned_rules = await db.parser_rules.find_one({"type": "learned"}, {"_id": 0})
        config = parse_questionnaire(request.raw_text, learned_rules=learned_rules)
        config['clientName'] = request.client_name
        return {"success": True, "config": config}
    except Exception as e:
        logger.error(f"Parse error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Parsing failed: {str(e)}")


class ParserFeedback(BaseModel):
    canvas_id: str
    corrections: List[Dict[str, Any]]


@api_router.post("/parser/feedback")
async def submit_parser_feedback(feedback: ParserFeedback):
    """Self-learning: Store corrections to improve future parsing."""
    try:
        parser = StrategyCanvasParser()
        learned = parser.generate_feedback(feedback.canvas_id, feedback.corrections)

        # Merge with existing learned rules
        existing = await db.parser_rules.find_one({"type": "learned"}, {"_id": 0})
        if existing:
            for key in ['component_overrides', 'icon_overrides']:
                if key in learned and key in existing:
                    existing[key].update(learned[key])
                elif key in learned:
                    existing[key] = learned[key]
            # Remove _id if it somehow got included
            existing.pop('_id', None)
            await db.parser_rules.update_one(
                {"type": "learned"},
                {"$set": existing}
            )
        else:
            learned['type'] = 'learned'
            await db.parser_rules.insert_one(learned)

        # Log the learning event - convert corrections to JSON-safe format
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
        raise HTTPException(status_code=500, detail=f"Failed to process feedback: {str(e)}")


@api_router.get("/parser/rules")
async def get_parser_rules():
    """Get current learned parser rules."""
    rules = await db.parser_rules.find_one({"type": "learned"}, {"_id": 0})
    return rules or {"type": "learned", "component_overrides": {}, "icon_overrides": {}}

@api_router.get("/canvases")
async def list_canvases():
    """List all canvases."""
    try:
        canvases = await db.canvases.find({}, {"_id": 0}).to_list(1000)
        
        # Convert datetime strings to datetime objects
        for canvas in canvases:
            if isinstance(canvas.get('created_at'), str):
                canvas['created_at'] = datetime.fromisoformat(canvas['created_at'])
            if isinstance(canvas.get('updated_at'), str):
                canvas['updated_at'] = datetime.fromisoformat(canvas['updated_at'])
        
        return canvases
    except Exception as e:
        logger.error(f"List canvases error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to list canvases")

@api_router.post("/canvases", response_model=Canvas)
async def create_canvas(canvas_data: CanvasCreate):
    """Create a new canvas."""
    try:
        # Calculate stats
        section_count = len(canvas_data.config.get('sections', []))
        question_count = sum(len(s.get('questions', [])) for s in canvas_data.config.get('sections', []))
        
        canvas = Canvas(
            client_name=canvas_data.client_name,
            config=canvas_data.config,
            section_count=section_count,
            question_count=question_count
        )
        
        doc = canvas.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        doc['updated_at'] = doc['updated_at'].isoformat()
        
        await db.canvases.insert_one(doc)
        
        logger.info(f"Canvas created: {canvas.id} - {canvas.client_name}")
        return canvas
    except Exception as e:
        logger.error(f"Create canvas error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create canvas: {str(e)}")

@api_router.get("/canvases/{canvas_id}")
async def get_canvas(canvas_id: str):
    """Get a specific canvas by ID."""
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
async def delete_canvas(canvas_id: str):
    """Delete a canvas and all its responses."""
    try:
        # Delete canvas
        result = await db.canvases.delete_one({"id": canvas_id})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Canvas not found")
        
        # Delete associated responses
        await db.canvas_states.delete_many({"canvas_id": canvas_id})
        
        logger.info(f"Canvas deleted: {canvas_id}")
        return {"success": True, "message": "Canvas deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete canvas error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete canvas")

@api_router.get("/canvases/{canvas_id}/responses")
async def get_canvas_responses(canvas_id: str):
    """Get all responses for a specific canvas."""
    try:
        responses = await db.canvas_states.find(
            {"canvas_id": canvas_id},
            {"_id": 0}
        ).to_list(1000)
        
        for response in responses:
            if isinstance(response.get('updated_at'), str):
                response['updated_at'] = datetime.fromisoformat(response['updated_at'])
        
        return responses
    except Exception as e:
        logger.error(f"Get responses error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get responses")

@api_router.get("/canvas/config")
async def get_canvas_config():
    """Get the default canvas configuration (deprecated - use /canvases/:id instead)."""
    try:
        config_path = ROOT_DIR / 'canvas_config.json'
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except Exception as e:
        logger.error(f"Config load error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to load canvas config")

@api_router.post("/canvas/deploy")
async def deploy_canvas(config: Dict[str, Any]):
    """Deploy a new canvas configuration."""
    try:
        # Calculate stats
        section_count = len(config.get('sections', []))
        question_count = sum(len(s.get('questions', [])) for s in config.get('sections', []))
        
        canvas = Canvas(
            client_name=config.get('clientName', 'Generated Canvas'),
            config=config,
            section_count=section_count,
            question_count=question_count
        )
        
        doc = canvas.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        doc['updated_at'] = doc['updated_at'].isoformat()
        
        await db.canvases.insert_one(doc)
        
        # Self-learning: Log this canvas structure for future pattern learning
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
        raise HTTPException(status_code=500, detail=f"Failed to deploy canvas: {str(e)}")

@api_router.post("/canvases/{canvas_id}/online")
async def mark_canvas_online(canvas_id: str):
    """Mark canvas as online (user is actively viewing)."""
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
    """Mark canvas as offline (user left)."""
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
        # Check if state exists
        existing = await db.canvas_states.find_one(
            {"canvas_id": state.canvas_id},
            {"_id": 0}
        )
        
        # Calculate completion percentage
        total_questions = len(state.answers)
        answered = sum(1 for v in state.answers.values() if v and (not isinstance(v, list) or len(v) > 0))
        completion_pct = round((answered / total_questions * 100)) if total_questions > 0 else 0
        
        if existing:
            # Update existing
            update_data = {
                "answers": state.answers,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            await db.canvas_states.update_one(
                {"canvas_id": state.canvas_id},
                {"$set": update_data}
            )
            result = await db.canvas_states.find_one(
                {"canvas_id": state.canvas_id},
                {"_id": 0}
            )
        else:
            # Create new
            state_obj = CanvasState(
                canvas_id=state.canvas_id,
                client_name=state.client_name,
                answers=state.answers
            )
            doc = state_obj.model_dump()
            doc['updated_at'] = doc['updated_at'].isoformat()
            await db.canvas_states.insert_one(doc)
            result = state_obj.model_dump()
        
        # Update canvas with completion status
        has_response = answered > 0  # Only True if at least one question is answered
        await db.canvases.update_one(
            {"id": state.canvas_id},
            {"$set": {
                "has_response": has_response,
                "completion_percentage": completion_pct,
                "last_activity": datetime.now(timezone.utc).isoformat()
            }}
        )
        
        # Convert ISO string back to datetime for response
        if isinstance(result['updated_at'], str):
            result['updated_at'] = datetime.fromisoformat(result['updated_at'])
        
        return result
    except Exception as e:
        logger.error(f"Save error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to save: {str(e)}")

@api_router.get("/canvas/{canvas_id}")
async def get_canvas_state(canvas_id: str):
    """Get canvas state by ID."""
    try:
        result = await db.canvas_states.find_one(
            {"canvas_id": canvas_id},
            {"_id": 0}
        )
        if not result:
            return {"canvas_id": canvas_id, "answers": {}}
        
        if isinstance(result.get('updated_at'), str):
            result['updated_at'] = datetime.fromisoformat(result['updated_at'])
        
        return result
    except Exception as e:
        logger.error(f"Get state error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get state: {str(e)}")

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

# ─── WebSocket for real-time collaborative editing ───
@app.websocket("/api/ws/canvas/{canvas_id}")
async def websocket_canvas(websocket: WebSocket, canvas_id: str):
    """WebSocket endpoint for real-time collaborative canvas editing."""
    user_id = f"user-{uuid.uuid4().hex[:8]}"

    # Verify canvas exists
    canvas = await db.canvases.find_one({"id": canvas_id}, {"_id": 0, "id": 1})
    if not canvas:
        await websocket.close(code=4004, reason="Canvas not found")
        return

    await manager.connect(websocket, canvas_id, user_id)

    # Send the user their assigned ID
    await websocket.send_text(json.dumps({
        "type": "connected",
        "user_id": user_id,
    }))

    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)

            if msg.get("type") == "field_update":
                # Broadcast field change to other clients
                await manager.broadcast_field_update(
                    canvas_id, websocket,
                    msg["field_id"], msg["value"], user_id
                )

                # Persist the single field to DB (merge into existing answers)
                await db.canvas_states.update_one(
                    {"canvas_id": canvas_id},
                    {
                        "$set": {
                            f"answers.{msg['field_id']}": msg["value"],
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

                # Update canvas completion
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
        # Broadcast updated presence after disconnect
        await manager._broadcast_presence(canvas_id)
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        manager.disconnect(websocket, canvas_id)
        await manager._broadcast_presence(canvas_id)


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()