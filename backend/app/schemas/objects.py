"""Interactive object schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class InteractiveObjectSchema(BaseModel):
    id: str
    object_id: str
    scene_id: str
    course_code: str
    display_name: str
    description: str
    knowledge_tags: list[str] = Field(default_factory=list)
    animation_triggers: list[str] = Field(default_factory=list)
    difficulty_level: int = 1
    prefab_reference: str | None = None


class InteractiveObjectListSchema(BaseModel):
    items: list[InteractiveObjectSchema] = Field(default_factory=list)
