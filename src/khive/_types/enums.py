from enum import Enum


class MemoryType(str, Enum):
    EPISODIC = "episodic"
    SEMANTIC = "semantic"


class FeedbackSignal(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"


class NoteChainKind(str, Enum):
    SUPERSEDES = "supersedes"
    REINFORCES = "reinforces"
    DISPUTES = "disputes"
    SIGNAL_CONTRIBUTION = "signal_contribution"


class TrustTier(str, Enum):
    UNTRUSTED = "untrusted"
    TRUSTED = "trusted"
    INNER = "inner"
    SYSTEM = "system"
    BLOCKED = "blocked"


class Priority(str, Enum):
    P0 = "p0"
    P1 = "p1"
    P2 = "p2"
    P3 = "p3"


class GtdStatus(str, Enum):
    INBOX = "inbox"
    NEXT = "next"
    WAITING = "waiting"
    DONE = "done"
    SOMEDAY = "someday"
    SCHEDULED = "scheduled"


class KanbanStatus(str, Enum):
    IN_PROGRESS = "in_progress"
    DONE = "done"
    BLOCKED = "blocked"


class EnergyLevel(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class EventKind(str, Enum):
    MEETING = "meeting"
    TIME_BLOCK = "time_block"
    REMINDER = "reminder"


class AreaStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"


class ProjectStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"
    ON_HOLD = "on_hold"
