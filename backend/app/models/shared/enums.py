"""Shared enumerations across domains."""

from enum import Enum


class ProjectStatus(str, Enum):
    """Project status enumeration."""

    ACTIVE = "active"
    ARCHIVED = "archived"


class MessageType(str, Enum):
    """Chat message type enumeration."""

    TEXT = "text"
    FILE = "file"
    SYSTEM = "system"


class UserPresenceStatus(str, Enum):
    """User presence status enumeration."""

    ONLINE = "online"
    AWAY = "away"
    OFFLINE = "offline"
