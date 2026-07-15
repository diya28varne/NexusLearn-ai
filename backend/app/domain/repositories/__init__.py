"""Repository interfaces (dependency inversion)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any

from app.domain.entities import Course, Session, User


class UserRepository(ABC):
    @abstractmethod
    async def get_by_firebase_uid(self, firebase_uid: str) -> User | None: ...

    @abstractmethod
    async def get_by_id(self, user_id: str) -> User | None: ...

    @abstractmethod
    async def create(self, user: dict[str, Any]) -> User: ...

    @abstractmethod
    async def update(self, user_id: str, updates: dict[str, Any]) -> User | None: ...

    @abstractmethod
    async def touch_last_active(self, user_id: str, timestamp: datetime) -> None: ...


class CourseRepository(ABC):
    @abstractmethod
    async def list_active(self) -> list[Course]: ...

    @abstractmethod
    async def get_by_code(self, code: str) -> Course | None: ...

    @abstractmethod
    async def get_by_id(self, course_id: str) -> Course | None: ...

    @abstractmethod
    async def upsert_seed(self, course: dict[str, Any]) -> Course: ...


class SessionRepository(ABC):
    @abstractmethod
    async def create(self, session: dict[str, Any]) -> Session: ...

    @abstractmethod
    async def get_by_id(self, session_id: str) -> Session | None: ...

    @abstractmethod
    async def update(self, session_id: str, updates: dict[str, Any]) -> Session | None: ...

    @abstractmethod
    async def count_active(self) -> int: ...

    @abstractmethod
    async def count_active_by_scene(self) -> dict[str, int]: ...

    @abstractmethod
    async def count_active_labs(self) -> int: ...

    @abstractmethod
    async def count_active_in_scene(self, scene_id: str, course_id: str | None = None) -> int: ...
