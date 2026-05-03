"""Agent integration: tool schema generation and execution for khive API."""

from __future__ import annotations

import copy
import inspect
from enum import Enum
from typing import Any, TYPE_CHECKING, get_args, get_origin, get_type_hints

from pydantic import BaseModel

if TYPE_CHECKING:
    from khive._core.base_client import _BaseClient


_DOTTED_ACTIONS: dict[tuple[str, str], str] = {
    ("memory", "note_create"): "note.create",
    ("memory", "note_correct"): "note.correct",
    ("memory", "note_chain"): "note.chain",
}

_PARAM_ALIASES: dict[str, str] = {
    "from_": "from",
}

_DESCRIPTIONS: dict[tuple[str, str], str] = {
    ("memory", "recall"): "Recall memories by semantic search",
    ("memory", "remember"): "Store a new memory",
    ("memory", "update"): "Update an existing memory by ID",
    ("memory", "forget"): "Delete a memory by ID",
    ("memory", "forget_batch"): "Batch delete memories by filter criteria",
    ("memory", "list"): "List stored memories with optional filters",
    ("memory", "feedback"): "Send relevance feedback for recalled memories",
    ("memory", "stats"): "Get memory storage statistics",
    ("memory", "note_create"): "Create an observational note on memory targets",
    ("memory", "note_correct"): "Correct or amend a prior note",
    ("memory", "note_chain"): "Retrieve the correction chain for a note target",
    ("communication", "send"): "Send a message to a lambda or entity",
    ("communication", "list"): "List messages with optional filters",
    ("communication", "read"): "Read a specific message by ID",
    ("communication", "mark_read"): "Mark a message as read",
    ("communication", "thread"): "Get messages in a thread",
    ("communication", "search"): "Search messages by query",
    ("communication", "archive"): "Archive a message",
    ("communication", "delete"): "Delete a message",
    ("communication", "discuss"): "Manage structured discussions",
    ("communication", "overview"): "Get communication overview and stats",
    ("communication", "messages_sync"): "Sync external messages from a source",
    ("communication", "messages_list"): "List external messages",
    ("communication", "messages_search"): "Search external messages",
    ("communication", "messages_threads"): "List external message threads",
    ("communication", "messages_thread"): "Get a specific external message thread",
    ("communication", "messages_send"): "Send an external message",
    ("communication", "route"): "Route a message to a contact with trust tier",
    ("communication", "check_boundary"): "Check content against topic boundaries",
    ("work", "list"): "List work items with optional filters",
    ("work", "next"): "Get next prioritized work items",
    ("work", "assign"): "Create and assign a new work item",
    ("work", "update"): "Update a work item",
    ("work", "complete"): "Mark a work item as complete",
    ("work", "delete"): "Delete a work item",
    ("work", "task_handoff"): "Hand off a task to another assignee",
    ("work", "task_archive"): "Archive completed tasks",
    ("work", "schedule_list"): "List scheduled events",
    ("work", "schedule_add"): "Add a scheduled event",
    ("work", "schedule_today"): "Get today's schedule",
    ("work", "schedule_delete"): "Delete a scheduled event",
    ("work", "schedule_sync"): "Sync schedule from external source",
    ("work", "schedule_get"): "Get a scheduled event by ID",
    ("work", "schedule_update"): "Update a scheduled event",
    ("work", "areas"): "List responsibility areas",
    ("work", "area_get"): "Get a responsibility area by ID",
    ("work", "area_create"): "Create a responsibility area",
    ("work", "area_update"): "Update a responsibility area",
    ("work", "project_create"): "Create a project within an area",
    ("work", "project_update"): "Update a project",
    ("work", "project_assign"): "Assign a task to a project",
    ("work", "queue_decision"): "Queue a decision for later resolution",
    ("work", "decisions"): "List pending decisions",
    ("work", "decide"): "Resolve a queued decision",
    ("graph", "search"): "Search knowledge graph nodes",
    ("graph", "create"): "Create a knowledge graph node",
    ("graph", "get"): "Get a knowledge graph node by ID",
    ("graph", "delete"): "Delete a knowledge graph node",
    ("graph", "link"): "Create a link between two graph nodes",
    ("graph", "unlink"): "Remove a link between two graph nodes",
    ("graph", "neighbors"): "Get neighboring nodes of a graph node",
}


def _unwrap_optional(tp: Any) -> Any:
    args = get_args(tp)
    if args and type(None) in args:
        non_none = [a for a in args if a is not type(None)]
        if len(non_none) == 1:
            return non_none[0]
    return tp


def _resolve_refs(schema: dict[str, Any]) -> dict[str, Any]:
    defs = schema.pop("$defs", {})
    if not defs:
        return schema

    def _resolve(obj: Any) -> Any:
        if isinstance(obj, dict):
            if "$ref" in obj:
                ref_name = obj["$ref"].split("/")[-1]
                if ref_name in defs:
                    resolved = defs[ref_name].copy()
                    resolved.pop("title", None)
                    return _resolve(resolved)
                return obj
            return {k: _resolve(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_resolve(item) for item in obj]
        return obj

    return _resolve(schema)


def _clean_model_schema(model: type[BaseModel]) -> dict[str, Any]:
    schema = model.model_json_schema()
    schema.pop("title", None)
    schema = _resolve_refs(schema)
    for prop in schema.get("properties", {}).values():
        if isinstance(prop, dict):
            prop.pop("title", None)
    return schema


def _type_to_schema(tp: Any) -> dict[str, Any]:
    tp = _unwrap_optional(tp)

    if tp is str:
        return {"type": "string"}
    if tp is int:
        return {"type": "integer"}
    if tp is float:
        return {"type": "number"}
    if tp is bool:
        return {"type": "boolean"}

    origin = get_origin(tp)
    args = get_args(tp)

    if origin is list:
        if args:
            inner = args[0]
            if isinstance(inner, type) and issubclass(inner, BaseModel):
                return {"type": "array", "items": _clean_model_schema(inner)}
            return {"type": "array", "items": _type_to_schema(inner)}
        return {"type": "array"}

    if origin is dict:
        return {"type": "object"}

    if isinstance(tp, type) and issubclass(tp, Enum):
        return {"type": "string", "enum": [e.value for e in tp]}

    if isinstance(tp, type) and issubclass(tp, BaseModel):
        return _clean_model_schema(tp)

    return {"type": "string"}


_ToolDef = dict[str, Any]
_tool_cache: list[_ToolDef] | None = None
_tool_index: dict[str, _ToolDef] | None = None


def _get_resource_classes() -> list[type]:
    from khive.memory.service import Memory
    from khive.communication.service import Communication
    from khive.work.service import Work
    from khive.graph.service import Graph

    return [Memory, Communication, Work, Graph]


def _introspect_method(service: str, name: str, method: Any) -> _ToolDef | None:
    try:
        hints = get_type_hints(method)
    except Exception:
        return None

    hints.pop("return", None)
    sig = inspect.signature(method)

    properties: dict[str, Any] = {}
    required: list[str] = []

    for pname, param in sig.parameters.items():
        if pname == "self" or param.kind == inspect.Parameter.VAR_KEYWORD:
            continue

        schema_name = _PARAM_ALIASES.get(pname, pname)
        tp = hints.get(pname, str)
        properties[schema_name] = _type_to_schema(tp)

        if param.default is inspect.Parameter.empty:
            required.append(schema_name)

    action = _DOTTED_ACTIONS.get((service, name), name)
    description = _DESCRIPTIONS.get((service, name), f"Invoke {service}.{action}")

    return {
        "_service": service,
        "_method": name,
        "_action": action,
        "name": f"{service}_{name}",
        "description": description,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": required,
        },
    }


def _get_all_tools() -> list[_ToolDef]:
    global _tool_cache
    if _tool_cache is not None:
        return _tool_cache

    tools: list[_ToolDef] = []
    for cls in _get_resource_classes():
        service = cls._service
        for name, method in inspect.getmembers(cls, predicate=inspect.isfunction):
            if name.startswith("_"):
                continue
            tool = _introspect_method(service, name, method)
            if tool is not None:
                tools.append(tool)

    tools.sort(key=lambda t: t["name"])
    _tool_cache = tools
    return tools


def _get_tool_index() -> dict[str, _ToolDef]:
    global _tool_index
    if _tool_index is None:
        _tool_index = {t["name"]: t for t in _get_all_tools()}
    return _tool_index


def _find_tool(tool_name: str) -> _ToolDef:
    index = _get_tool_index()
    if tool_name not in index:
        raise ValueError(f"Unknown tool: {tool_name}")
    return index[tool_name]


def list_tools(*, services: list[str] | None = None) -> list[str]:
    """Return tool names, optionally filtered by service."""
    tools = _get_all_tools()
    if services:
        tools = [t for t in tools if t["_service"] in services]
    return [t["name"] for t in tools]


def to_openai_tools(
    *,
    services: list[str] | None = None,
    strict: bool = False,
) -> list[dict[str, Any]]:
    """Generate tool schemas in OpenAI function calling format."""
    result: list[dict[str, Any]] = []
    for tool in _get_all_tools():
        if services and tool["_service"] not in services:
            continue
        if strict:
            params = copy.deepcopy(tool["parameters"])
            params["additionalProperties"] = False
        else:
            params = tool["parameters"]
        func: dict[str, Any] = {
            "name": tool["name"],
            "description": tool["description"],
            "parameters": params,
        }
        if strict:
            func["strict"] = True
        result.append({"type": "function", "function": func})
    return result


def to_anthropic_tools(
    *,
    services: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Generate tool schemas in Anthropic tool use format."""
    result: list[dict[str, Any]] = []
    for tool in _get_all_tools():
        if services and tool["_service"] not in services:
            continue
        result.append(
            {
                "name": tool["name"],
                "description": tool["description"],
                "input_schema": tool["parameters"],
            }
        )
    return result


def to_mcp_tools(
    *,
    services: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Generate tool schemas in MCP (Model Context Protocol) format."""
    result: list[dict[str, Any]] = []
    for tool in _get_all_tools():
        if services and tool["_service"] not in services:
            continue
        service = tool["_service"]
        method = tool["_method"]
        result.append(
            {
                "name": tool["name"],
                "title": f"{service.title()} {method.replace('_', ' ').title()}",
                "description": tool["description"],
                "inputSchema": tool["parameters"],
            }
        )
    return result


class ToolExporter:
    """Export khive API operations as tool schemas and execute tool calls."""

    def __init__(self, client: _BaseClient) -> None:
        self._client = client

    def list_tools(self, *, services: list[str] | None = None) -> list[str]:
        return list_tools(services=services)

    def to_openai_tools(
        self, *, services: list[str] | None = None, strict: bool = False
    ) -> list[dict[str, Any]]:
        return to_openai_tools(services=services, strict=strict)

    def to_anthropic_tools(self, *, services: list[str] | None = None) -> list[dict[str, Any]]:
        return to_anthropic_tools(services=services)

    def to_mcp_tools(self, *, services: list[str] | None = None) -> list[dict[str, Any]]:
        return to_mcp_tools(services=services)

    def execute(self, tool_name: str, arguments: dict[str, Any] | None = None) -> Any:
        """Execute a tool call synchronously."""
        tool = _find_tool(tool_name)
        return self._client._request(tool["_service"], tool["_action"], body=arguments or {})

    async def aexecute(self, tool_name: str, arguments: dict[str, Any] | None = None) -> Any:
        """Execute a tool call asynchronously."""
        tool = _find_tool(tool_name)
        return await self._client._request(tool["_service"], tool["_action"], body=arguments or {})
