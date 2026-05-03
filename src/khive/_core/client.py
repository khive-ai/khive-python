from __future__ import annotations

from functools import cached_property
from typing import TYPE_CHECKING

from khive._core.base_client import _SyncClient, _AsyncClient

if TYPE_CHECKING:
    from khive.memory.service import Memory, AsyncMemory
    from khive.communication.service import Communication, AsyncCommunication
    from khive.work.service import Work, AsyncWork
    from khive.graph.service import Graph, AsyncGraph
    from khive._core.tools import ToolExporter


class Khive(_SyncClient):
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        namespace: str | None = None,
        timeout: float = 60.0,
        max_retries: int = 2,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            namespace=namespace,
            timeout=timeout,
            max_retries=max_retries,
            default_headers=default_headers,
        )

    @cached_property
    def memory(self) -> Memory:
        from khive.memory.service import Memory

        return Memory(self)

    @cached_property
    def communication(self) -> Communication:
        from khive.communication.service import Communication

        return Communication(self)

    @cached_property
    def work(self) -> Work:
        from khive.work.service import Work

        return Work(self)

    @cached_property
    def graph(self) -> Graph:
        from khive.graph.service import Graph

        return Graph(self)

    @cached_property
    def tools(self) -> ToolExporter:
        from khive._core.tools import ToolExporter

        return ToolExporter(self)


class AsyncKhive(_AsyncClient):
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        namespace: str | None = None,
        timeout: float = 60.0,
        max_retries: int = 2,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            namespace=namespace,
            timeout=timeout,
            max_retries=max_retries,
            default_headers=default_headers,
        )

    @cached_property
    def memory(self) -> AsyncMemory:
        from khive.memory.service import AsyncMemory

        return AsyncMemory(self)

    @cached_property
    def communication(self) -> AsyncCommunication:
        from khive.communication.service import AsyncCommunication

        return AsyncCommunication(self)

    @cached_property
    def work(self) -> AsyncWork:
        from khive.work.service import AsyncWork

        return AsyncWork(self)

    @cached_property
    def graph(self) -> AsyncGraph:
        from khive.graph.service import AsyncGraph

        return AsyncGraph(self)

    @cached_property
    def tools(self) -> ToolExporter:
        from khive._core.tools import ToolExporter

        return ToolExporter(self)
