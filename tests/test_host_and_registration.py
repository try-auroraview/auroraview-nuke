"""Shared contract and opt-in registry checks; Nuke SDK is mocked."""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

from auroraview.adapter import (
    AdapterPriority,
    EmbedMode,
    Feature,
    RegistrationConflict,
    ThreadModel,
    UiFramework,
    get_host_package,
    get_host_registry,
)
from auroraview.adapter.hosts import NukeHostAdapter as BundledHost
from auroraview.utils.thread_dispatcher import registry
from auroraview.utils.thread_dispatcher.backends.nuke import NukeDispatcherBackend as BundledNuke
from test_dispatcher import FakeNuke

from auroraview_nuke import NukeDispatcherBackend, NukeHostAdapter, register


class HostTests(unittest.TestCase):
    def setUp(self):
        self.sdk = FakeNuke()
        modules = patch.dict(
            sys.modules,
            {
                "nuke": self.sdk.utils,
            },
        )
        modules.start()
        self.addCleanup(modules.stop)
        self.host = NukeHostAdapter()

    def test_metadata_matches_existing_core_contract(self):
        self.assertIsNot(NukeHostAdapter, BundledHost)
        self.assertEqual(self.host.id, "nuke")
        self.assertEqual(self.host.display_name, "Foundry Nuke")
        self.assertEqual(self.host.ui_framework, UiFramework.QT)
        self.assertEqual(self.host.thread_model, ThreadModel.HOST_UI_THREAD)
        self.assertEqual(self.host.embed_mode, EmbedMode.NATIVE_CHILD)
        self.assertEqual(self.host.capabilities(), BundledHost().capabilities())
        self.assertTrue(self.host.probe(Feature.MAIN_THREAD_DISPATCH).is_supported)
        self.assertIsNone(self.host.parent_handle())

    def test_detection_and_dispatch_use_owned_backend(self):
        self.assertTrue(self.host.detect())
        self.assertIs(type(self.host._backend()), NukeDispatcherBackend)
        self.assertEqual(self.host.dispatcher_backend(), "NukeDispatcherBackend")
        events = []
        self.host.run_deferred(events.append, "deferred")
        self.assertEqual(events, [])
        self.sdk.pump()
        self.assertEqual(events, ["deferred"])

    def test_sdk_absence_is_not_a_detected_host(self):
        with patch.dict(sys.modules, {"nuke": None}):
            self.assertFalse(NukeHostAdapter().detect())
            self.assertIsNone(NukeHostAdapter().version())


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.sdk = FakeNuke()
        modules = patch.dict(sys.modules, {"nuke": self.sdk.utils})
        modules.start()
        self.addCleanup(modules.stop)
        environment = patch.dict(os.environ, {"AURORAVIEW_DISPATCHER": "", "AURORAVIEW_HOST": ""})
        environment.start()
        self.addCleanup(environment.stop)
        registry.clear_dispatcher_backends()
        get_host_registry().clear()
        self.addCleanup(registry.clear_dispatcher_backends)
        self.addCleanup(get_host_registry().clear)

    def assert_owned_slot(self):
        pair = get_host_package("nuke")
        self.assertIs(pair.host.spec, NukeHostAdapter)
        self.assertIs(pair.dispatcher.spec, NukeDispatcherBackend)
        self.assertEqual(pair.host.priority, registry.DispatcherPriority.NUKE)
        self.assertEqual(pair.dispatcher.priority, pair.host.priority)
        self.assertEqual(pair.dispatcher.name, "Nuke")
        self.assertIs(type(registry.get_dispatcher_backend()), NukeDispatcherBackend)
        self.assertIs(type(get_host_registry().detect("nuke").value), NukeHostAdapter)

    def test_registration_uses_public_metadata_without_sdk_discovery(self):
        with patch.object(registry, "list_dispatcher_backends", side_effect=AssertionError):
            with patch.object(NukeDispatcherBackend, "is_available") as probe:
                register()
                before = get_host_package("nuke")
                register()
                self.assertEqual(get_host_package("nuke"), before)
                probe.assert_not_called()
        self.assert_owned_slot()

    def test_registration_and_catalog_do_not_construct_or_probe_plugins(self):
        constructed = Mock()

        class OtherBackend(NukeDispatcherBackend):
            def __init__(self):
                constructed()

        registry.register_dispatcher_backend(OtherBackend, priority=10, name="Pipeline")
        with patch.object(registry, "list_dispatcher_backends", side_effect=AssertionError):
            with patch.object(NukeDispatcherBackend, "is_available") as probe:
                register()
                register()
                (row,) = get_host_registry().catalog("nuke")
                probe.assert_not_called()
        constructed.assert_not_called()
        self.assertEqual(row["id"], "nuke")
        self.assertEqual(row["status"], "registered")
        self.assertEqual(row["priority"], AdapterPriority.NUKE)
        self.assertEqual(row["thread_model"], ThreadModel.HOST_UI_THREAD)
        self.assertEqual(row["ui_framework"], UiFramework.QT)

    def test_occupied_dispatcher_keeps_both_owners_and_cache(self):
        class CustomBackend(NukeDispatcherBackend):
            pass

        hosts = get_host_registry()
        original = hosts.get_entry("nuke")
        registry.register_dispatcher_backend(CustomBackend, priority=500, name="Nuke")
        selected = registry.get_dispatcher_backend()
        self.assertIs(type(selected), CustomBackend)
        with self.assertRaises(RegistrationConflict):
            register()
        self.assertEqual(hosts.get_entry("nuke"), original)
        self.assertIs(registry.get_dispatcher_backend(), selected)

    def test_occupied_host_keeps_dispatcher_and_never_calls_factory(self):
        hosts = get_host_registry()
        factory = Mock(side_effect=AssertionError)
        hosts.register(factory, priority=500, name="nuke")
        selected = registry.get_dispatcher_backend()
        with self.assertRaises(RegistrationConflict):
            register()
        self.assertEqual(hosts.get_entry("nuke"), (500, factory, "nuke"))
        self.assertIs(registry.get_dispatcher_backend(), selected)
        factory.assert_not_called()

    def test_registration_does_not_rename_an_aliased_class(self):
        hosts = get_host_registry()
        hosts.register(NukeHostAdapter, priority=500, name="pipeline")
        with self.assertRaisesRegex(RegistrationConflict, "pipeline"):
            register()
        self.assertIs(hosts.get_entry("pipeline")[1], NukeHostAdapter)
        hosts.unregister("pipeline")
        registry.register_dispatcher_backend(NukeDispatcherBackend, priority=500, name="Studio")
        with self.assertRaisesRegex(RegistrationConflict, "Studio"):
            register()
        self.assertIn((500, "Studio", True), registry.list_dispatcher_backends())

    def test_registration_preserves_explicit_priority_changes(self):
        hosts = get_host_registry()
        hosts.register(BundledHost, priority=500, name="nuke")
        with self.assertRaises(RegistrationConflict):
            register()
        self.assertEqual(hosts.get_entry("nuke"), (500, BundledHost, "nuke"))
        hosts.clear()
        registry.register_dispatcher_backend(BundledNuke, priority=500, name="Nuke")
        with self.assertRaises(RegistrationConflict):
            register()
        self.assertIn((500, "Nuke", True), registry.list_dispatcher_backends())

    def test_register_before_discovery_initializes_and_replaces_builtins(self):
        register()
        self.assert_owned_slot()
        self.assertIn("Houdini", [entry[1] for entry in registry.list_dispatcher_backends()])
        self.assertIn("houdini", get_host_registry().names())

    def test_register_after_cached_legacy_selection_invalidates_cache(self):
        self.assertIs(type(registry.get_dispatcher_backend()), BundledNuke)
        self.assertIs(type(get_host_registry().detect(env_override="nuke").value), BundledHost)
        register()
        self.assert_owned_slot()

    def test_repeated_registration_has_one_canonical_slot(self):
        register()
        register()
        self.assert_owned_slot()

    def test_named_slot_accepts_a_lazy_package_spec(self):
        get_host_registry().register(
            "auroraview.adapter.hosts:NukeHostAdapter", priority=AdapterPriority.NUKE, name="nuke"
        )
        registry.register_dispatcher_backend(
            NukeHostAdapter.dispatcher_spec,
            priority=registry.DispatcherPriority.NUKE,
            name="Nuke",
        )
        register()
        self.assert_owned_slot()

    def test_other_plugin_and_host_slots_are_preserved(self):
        class OtherBackend(NukeDispatcherBackend):
            pass

        registry.list_dispatcher_backends()
        registry.register_dispatcher_backend(OtherBackend, priority=10, name="OtherPlugin")
        hosts = get_host_registry()
        hosts.register(BundledHost, priority=10, name="other-plugin")
        register()
        self.assertIn("OtherPlugin", [entry[1] for entry in registry.list_dispatcher_backends()])
        self.assertIn("other-plugin", hosts.names())


class FreshProcessTests(unittest.TestCase):
    def fresh(self, script):
        result = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True,
            text=True,
            env=os.environ.copy(),
            timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_import_does_not_load_nuke_sdk_or_register(self):
        self.fresh(
            "import sys\n"
            "from auroraview.adapter import get_host_registry\n"
            "from auroraview.utils.thread_dispatcher import registry\n"
            "hosts = get_host_registry().names()\n"
            "before = get_host_registry().get_entry('nuke')\n"
            "import auroraview_nuke\n"
            "assert 'nuke' not in sys.modules\n"
            "assert get_host_registry().names() == hosts\n"
            "assert get_host_registry().get_entry('nuke') == before\n"
        )

    def test_registration_without_sdk_keeps_nuke_unavailable_and_falls_back(self):
        self.fresh(
            "import sys\n"
            "sys.modules['nuke'] = None\n"
            "from auroraview_nuke import register\n"
            "register()\n"
            "from auroraview.utils.thread_dispatcher import registry\n"
            "from auroraview.adapter import get_host_registry\n"
            "nuke = [item for item in registry.list_dispatcher_backends() if item[1] == 'Nuke']\n"
            "assert len(nuke) == 1 and nuke[0][2] is False\n"
            "selection = get_host_registry().detect(env_override='nuke')\n"
            "assert selection.value.id == 'standalone' and selection.has_warnings\n"
        )

    def test_canonical_first_preserves_legacy_class_and_contract(self):
        self.fresh(
            "from auroraview_nuke import NukeHostAdapter as New\n"
            "from auroraview.adapter.hosts import NukeHostAdapter as Old\n"
            "from auroraview.adapter import HostAdapter\n"
            "assert New is not Old and issubclass(New, HostAdapter)\n"
            "assert New.id == Old.id == 'nuke'\n"
        )

    def test_legacy_first_preserves_legacy_class_and_contract(self):
        self.fresh(
            "from auroraview.adapter.hosts import NukeHostAdapter as Old\n"
            "from auroraview_nuke import NukeHostAdapter as New\n"
            "from auroraview.adapter import HostAdapter\n"
            "assert New is not Old and issubclass(New, HostAdapter)\n"
            "assert New.id == Old.id == 'nuke'\n"
        )
