from __future__ import annotations

from khive.graph.types import (
    GraphSearchResponse,
    GraphCreateResponse,
    GraphLinkResponse,
    GraphUnlinkResponse,
    GraphNeighborsResponse,
)


class TestGraphLink:
    def test_link(self, sync_client, transport):
        transport.add_response(
            "graph.link",
            result={
                "source": "node-1",
                "target": "node-2",
                "relation": "knows",
                "status": "created",
            },
        )
        result = sync_client.graph.link(source="node-1", target="node-2", relation="knows")
        assert isinstance(result, GraphLinkResponse)
        assert result.source == "node-1"
        assert result.target == "node-2"
        assert result.relation == "knows"
        body = transport.last_body
        assert body["source"] == "node-1"
        assert body["target"] == "node-2"
        assert body["relation"] == "knows"

    def test_unlink(self, sync_client, transport):
        transport.add_response(
            "graph.unlink",
            result={"source": "node-1", "target": "node-2", "status": "deleted"},
        )
        result = sync_client.graph.unlink(source="node-1", target="node-2")
        assert isinstance(result, GraphUnlinkResponse)
        assert result.status == "deleted"


class TestGraphSearch:
    def test_search_by_query(self, sync_client, transport):
        transport.add_response(
            "graph.search",
            result={
                "nodes": [
                    {"id": "n1", "type": "person", "name": "Alice"},
                    {"id": "n2", "type": "person", "name": "Bob"},
                ]
            },
        )
        result = sync_client.graph.search(query="person", limit=10)
        assert isinstance(result, GraphSearchResponse)
        assert len(result.nodes) == 2
        assert result.nodes[0]["name"] == "Alice"
        body = transport.last_body
        assert body["query"] == "person"
        assert body["limit"] == 10

    def test_search_by_name(self, sync_client, transport):
        transport.add_response(
            "graph.search",
            result={"nodes": [{"id": "n1", "type": "company", "name": "Acme"}]},
        )
        sync_client.graph.search(name="Acme", type="company")
        body = transport.last_body
        assert body["name"] == "Acme"
        assert body["type"] == "company"


class TestGraphCreate:
    def test_create_node(self, sync_client, transport):
        transport.add_response("graph.create", result={"id": "new-node", "status": "created"})
        result = sync_client.graph.create(
            type="person",
            name="Charlie",
            entity_type="contact",
            properties={"email": "charlie@example.com"},
        )
        assert isinstance(result, GraphCreateResponse)
        assert result.id == "new-node"
        body = transport.last_body
        assert body["type"] == "person"
        assert body["name"] == "Charlie"
        assert body["entity_type"] == "contact"


class TestGraphNeighbors:
    def test_neighbors(self, sync_client, transport):
        transport.add_response(
            "graph.neighbors",
            result={
                "nodes": [{"id": "n2", "type": "person", "name": "Bob"}],
                "edges": [{"source": "n1", "target": "n2", "relation": "colleague"}],
            },
        )
        result = sync_client.graph.neighbors(id="n1", relation="colleague")
        assert isinstance(result, GraphNeighborsResponse)
        assert len(result.nodes) == 1
        assert result.edges is not None
        assert result.edges[0]["relation"] == "colleague"


class TestAsyncGraph:
    async def test_async_link(self, async_client, transport):
        transport.add_response(
            "graph.link",
            result={
                "source": "a",
                "target": "b",
                "relation": "related",
                "status": "created",
            },
        )
        result = await async_client.graph.link(source="a", target="b", relation="related")
        assert result.source == "a"
        assert result.relation == "related"

    async def test_async_search(self, async_client, transport):
        transport.add_response(
            "graph.search",
            result={"nodes": [{"id": "n1", "type": "org", "name": "Test"}]},
        )
        result = await async_client.graph.search(query="org")
        assert len(result.nodes) == 1
        assert result.nodes[0]["type"] == "org"

    async def test_async_neighbors(self, async_client, transport):
        transport.add_response(
            "graph.neighbors",
            result={"nodes": [], "edges": None},
        )
        result = await async_client.graph.neighbors(id="n1")
        assert result.nodes == []
