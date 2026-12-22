"""Explicit activation of Nuke in the Core registries."""

from __future__ import annotations

from typing import Iterable, Tuple

from auroraview.adapter import AdapterPriority, get_host_registry
from auroraview.adapter import NukeHostAdapter as CoreHost
from auroraview.utils.thread_dispatcher import (
    DispatcherPriority,
    register_dispatcher_backend,
    registry,
)
from auroraview.utils.thread_dispatcher import NukeDispatcherBackend as CoreDispatcher

from .dispatcher import NukeDispatcherBackend
from .host import NukeHostAdapter

Entry = Tuple[int, object, str]


def _dispatcher_entries() -> Iterable[Entry]:
    # Core 0.5's public listing probes every SDK. Keep the read-only access
    # to its unprobed entries and its own slot naming rule in one place.
    for priority, spec, hint in registry._DISPATCHER_BACKENDS:
        yield priority, spec, registry._get_spec_name(spec, hint)


def _check_slot(
    entries: Iterable[Entry], slot: str, priority: int, builtin: type, candidate: type
) -> None:
    """Core replaces entries by name or by class. Check both before writing."""
    specs = {f"{cls.__module__}:{cls.__name__}" for cls in (builtin, candidate)}
    for rank, spec, name in entries:
        if name == slot:
            owned = (
                spec is builtin or spec is candidate or (isinstance(spec, str) and spec in specs)
            )
            if not owned or rank != priority:
                raise RuntimeError(f"Cannot replace the custom Nuke registration {name!r}")
        elif spec is candidate:
            raise RuntimeError(f"Nuke is already registered as {name!r}")


def register() -> None:
    """Install the Nuke host and dispatcher on startup without probing SDKs."""
    hosts = get_host_registry()
    entries = (hosts.get_entry(name) for name in hosts.names())
    _check_slot(
        (entry for entry in entries if entry is not None),
        NukeHostAdapter.id,
        AdapterPriority.NUKE,
        CoreHost,
        NukeHostAdapter,
    )
    _check_slot(
        _dispatcher_entries(),
        "Nuke",
        DispatcherPriority.NUKE,
        CoreDispatcher,
        NukeDispatcherBackend,
    )
    register_dispatcher_backend(
        NukeDispatcherBackend, priority=DispatcherPriority.NUKE, name="Nuke"
    )
    hosts.register(NukeHostAdapter, priority=AdapterPriority.NUKE)
