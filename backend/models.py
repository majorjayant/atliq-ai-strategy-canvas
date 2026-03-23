"""Pydantic models for Strategy Canvas Generator API."""

from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any, Optional
import uuid
from datetime import datetime, timezone
import re


# ─── Validators ───

def validate_field_id(field_id: str) -> str:
    """Sanitize field_id to prevent MongoDB injection via dot/$ operators."""
    if not field_id or not isinstance(field_id, str):
        raise ValueError("field_id must be a non-empty string")
    if len(field_id) > 200:
        raise ValueError("field_id too long")
    if field_id.startswith("$") or ".." in field_id:
        raise ValueError("field_id contains invalid characters")
    if not re.match(r'^[a-zA-Z0-9_\-\.]+$', field_id):
        raise ValueError("field_id contains invalid characters")
    return field_id


# ─── Status Models ───

class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class StatusCheckCreate(BaseModel):
    client_name: str


# ─── Auth Models ───

class UserRegister(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    name: str = Field(..., min_length=1, max_length=100)


class UserLogin(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str = "user"
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ─── Admin Models ───

class AdminUserCreate(BaseModel):
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    name: str = Field(..., min_length=1, max_length=100)
    role: str = Field(default="user", pattern=r"^(user|superadmin)$")


class AdminUserUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    password: Optional[str] = Field(default=None, min_length=6, max_length=128)
    role: Optional[str] = Field(default=None, pattern=r"^(user|superadmin)$")


# ─── Canvas Models ───

class ParseRequest(BaseModel):
    raw_text: str = Field(..., max_length=100000)
    client_name: Optional[str] = "Generated Canvas"


class AIParseRequest(BaseModel):
    raw_text: str = Field(..., max_length=100000)
    client_name: Optional[str] = "Generated Canvas"
    ai_model: Optional[str] = None
    temperature: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class CanvasLayoutUpdate(BaseModel):
    sections: Dict[str, Dict[str, Any]]  # { sectionId: { x, y, width, height } }
    questions: Optional[Dict[str, Dict[str, Any]]] = None


class CanvasCreate(BaseModel):
    client_name: str = Field(..., min_length=1, max_length=500)
    config: Dict[str, Any]


class Canvas(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    config: Dict[str, Any]
    owner_id: Optional[str] = None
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


class ParserFeedback(BaseModel):
    canvas_id: str
    corrections: List[Dict[str, Any]]


# ─── Template Models ───

class TemplateResponse(BaseModel):
    id: str
    name: str
    description: str
    category: str
    icon: str
    question_count: int
    section_count: int
