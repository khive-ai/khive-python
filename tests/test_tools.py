from __future__ import annotations

import khive._core.tools as tools_module
from khive._core.tools import (
    list_tools,
    to_openai_tools,
    to_anthropic_tools,
    to_mcp_tools,
)


class TestListTools:
    def test_total_count(self):
        names = list_tools()
        assert len(names) == 61

    def test_returns_strings(self):
        names = list_tools()
        assert all(isinstance(n, str) for n in names)

    def test_names_sorted(self):
        names = list_tools()
        assert names == sorted(names)

    def test_service_prefix(self):
        names = list_tools()
        assert "memory_recall" in names
        assert "graph_link" in names
        assert "work_assign" in names
        assert "communication_send" in names


class TestServiceFiltering:
    def test_filter_memory(self):
        names = list_tools(services=["memory"])
        assert len(names) == 11
        assert all(n.startswith("memory_") for n in names)

    def test_filter_graph(self):
        names = list_tools(services=["graph"])
        assert len(names) == 7

    def test_filter_multiple(self):
        names = list_tools(services=["memory", "graph"])
        assert len(names) == 18
        assert all(n.startswith("memory_") or n.startswith("graph_") for n in names)

    def test_filter_empty_list(self):
        names = list_tools(services=["nonexistent"])
        assert names == []


class TestOpenAIFormat:
    def test_structure(self):
        tools = to_openai_tools(services=["graph"])
        assert len(tools) == 7
        tool = tools[0]
        assert tool["type"] == "function"
        assert "function" in tool
        func = tool["function"]
        assert "name" in func
        assert "description" in func
        assert "parameters" in func
        params = func["parameters"]
        assert params["type"] == "object"
        assert "properties" in params
        assert "required" in params

    def test_strict_mode(self):
        tools = to_openai_tools(services=["graph"], strict=True)
        for tool in tools:
            func = tool["function"]
            assert func.get("strict") is True
            assert func["parameters"]["additionalProperties"] is False

    def test_non_strict_no_extra_fields(self):
        tools = to_openai_tools(services=["graph"], strict=False)
        for tool in tools:
            func = tool["function"]
            assert "strict" not in func
            assert "additionalProperties" not in func["parameters"]

    def test_total_count(self):
        tools = to_openai_tools()
        assert len(tools) == 61


class TestAnthropicFormat:
    def test_structure(self):
        tools = to_anthropic_tools(services=["graph"])
        assert len(tools) == 7
        tool = tools[0]
        assert "name" in tool
        assert "description" in tool
        assert "input_schema" in tool
        schema = tool["input_schema"]
        assert schema["type"] == "object"
        assert "properties" in schema
        assert "required" in schema

    def test_no_type_function_wrapper(self):
        tools = to_anthropic_tools(services=["graph"])
        for tool in tools:
            assert "type" not in tool or tool.get("type") != "function"
            assert "function" not in tool


class TestMCPFormat:
    def test_structure(self):
        tools = to_mcp_tools(services=["graph"])
        assert len(tools) == 7
        tool = tools[0]
        assert "name" in tool
        assert "title" in tool
        assert "description" in tool
        assert "inputSchema" in tool
        schema = tool["inputSchema"]
        assert schema["type"] == "object"

    def test_title_format(self):
        tools = to_mcp_tools(services=["memory"])
        recall_tool = next(t for t in tools if t["name"] == "memory_recall")
        assert recall_tool["title"] == "Memory Recall"

    def test_dotted_action_title(self):
        tools = to_mcp_tools(services=["memory"])
        note_tool = next(t for t in tools if t["name"] == "memory_note_create")
        assert note_tool["title"] == "Memory Note Create"


class TestParameterTypes:
    def _get_tool(self, name):
        tools = to_openai_tools()
        for t in tools:
            if t["function"]["name"] == name:
                return t["function"]
        raise ValueError(f"Tool {name} not found")

    def test_string_param(self):
        func = self._get_tool("memory_recall")
        assert func["parameters"]["properties"]["query"]["type"] == "string"

    def test_integer_param(self):
        func = self._get_tool("memory_recall")
        assert func["parameters"]["properties"]["limit"]["type"] == "integer"

    def test_float_param(self):
        func = self._get_tool("memory_recall")
        assert func["parameters"]["properties"]["min_score"]["type"] == "number"

    def test_bool_param(self):
        func = self._get_tool("memory_recall")
        assert func["parameters"]["properties"]["force"]["type"] == "boolean"

    def test_enum_param_values(self):
        func = self._get_tool("memory_recall")
        mem_type = func["parameters"]["properties"]["memory_type"]
        assert mem_type["type"] == "string"
        assert "enum" in mem_type
        assert "episodic" in mem_type["enum"]
        assert "semantic" in mem_type["enum"]

    def test_list_param(self):
        func = self._get_tool("memory_recall")
        tags = func["parameters"]["properties"]["tags"]
        assert tags["type"] == "array"

    def test_dict_param(self):
        func = self._get_tool("memory_recall")
        weights = func["parameters"]["properties"]["weights"]
        assert weights["type"] == "object"

    def test_required_fields(self):
        func = self._get_tool("memory_recall")
        assert "query" in func["parameters"]["required"]

    def test_optional_not_in_required(self):
        func = self._get_tool("memory_recall")
        assert "limit" not in func["parameters"]["required"]
        assert "tags" not in func["parameters"]["required"]


class TestDottedActions:
    def test_note_create_action(self):
        index = tools_module._get_tool_index()
        tool = index["memory_note_create"]
        assert tool["_action"] == "note.create"

    def test_note_correct_action(self):
        index = tools_module._get_tool_index()
        tool = index["memory_note_correct"]
        assert tool["_action"] == "note.correct"

    def test_note_chain_action(self):
        index = tools_module._get_tool_index()
        tool = index["memory_note_chain"]
        assert tool["_action"] == "note.chain"


class TestParamAliases:
    def test_from_alias(self):
        func = None
        for t in to_openai_tools(services=["communication"]):
            if t["function"]["name"] == "communication_send":
                func = t["function"]
                break
        assert func is not None
        props = func["parameters"]["properties"]
        assert "from" in props
        assert "from_" not in props


class TestNoParamTools:
    def test_stats_empty_properties(self):
        func = None
        for t in to_openai_tools(services=["memory"]):
            if t["function"]["name"] == "memory_stats":
                func = t["function"]
                break
        assert func is not None
        assert func["parameters"]["properties"] == {}
        assert func["parameters"]["required"] == []


class TestToolExporterExecution:
    def test_execute(self, sync_client, transport):
        transport.add_response(
            "memory.recall",
            result={"items": [{"id": "m1", "content": "test"}]},
        )
        result = sync_client.tools.execute("memory_recall", {"query": "test"})
        assert result == {"items": [{"id": "m1", "content": "test"}]}

    async def test_aexecute(self, async_client, transport):
        transport.add_response(
            "memory.recall",
            result={"items": []},
        )
        result = await async_client.tools.aexecute("memory_recall", {"query": "test"})
        assert result == {"items": []}

    def test_execute_unknown_tool(self, sync_client):
        import pytest

        with pytest.raises(ValueError, match="Unknown tool"):
            sync_client.tools.execute("nonexistent_tool", {})


class TestToolDescriptions:
    def test_all_tools_have_descriptions(self):
        tools = to_openai_tools()
        for tool in tools:
            desc = tool["function"]["description"]
            assert desc
            assert "Invoke" not in desc or desc.startswith("Invoke")
