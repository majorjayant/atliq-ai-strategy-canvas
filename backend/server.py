from fastapi import FastAPI, APIRouter, HTTPException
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
from parser import parse_questionnaire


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
    response_count: int = 0
    completed_responses: int = 0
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
    """Parse raw questionnaire text into structured JSON config."""
    try:
        config = parse_questionnaire(request.raw_text)
        config['clientName'] = request.client_name
        return {"success": True, "config": config}
    except Exception as e:
        logger.error(f"Parse error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Parsing failed: {str(e)}")

@api_router.get("/canvas/config")
async def get_canvas_config():
    """Get the default canvas configuration."""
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
        config_path = ROOT_DIR / 'canvas_config.json'
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        logger.info(f"Canvas deployed: {config.get('clientName', 'Unknown')}")
        return {"success": True, "message": "Canvas deployed successfully"}
    except Exception as e:
        logger.error(f"Deploy error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to deploy canvas: {str(e)}")

@api_router.post("/canvas/save", response_model=CanvasState)
async def save_canvas_state(state: CanvasStateCreate):
    """Save canvas state to database."""
    try:
        # Check if state exists
        existing = await db.canvas_states.find_one(
            {"canvas_id": state.canvas_id},
            {"_id": 0}
        )
        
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