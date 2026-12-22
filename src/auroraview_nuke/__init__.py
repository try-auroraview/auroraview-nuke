# -*- coding: utf-8 -*-
"""Opt-in Nuke adapter. Importing this package never registers a backend."""

from __future__ import annotations

from auroraview import adapter

from .dispatcher import NukeDispatcherBackend
from .host import NukeHostAdapter

__all__ = ["NukeDispatcherBackend", "NukeHostAdapter", "register"]


def register() -> None:
    """Activate Nuke on the owner thread before creating views."""
    adapter.register_host_package(NukeHostAdapter, NukeDispatcherBackend)
