"""Nuke-specific API guards and existing Core registry behavior."""

from __future__ import annotations

import sys
import threading
import unittest
from unittest.mock import patch

from test_dispatcher import FakeNuke

from auroraview_nuke import NukeDispatcherBackend, NukeHostAdapter


class NukePolicyTests(unittest.TestCase):
    def setUp(self):
        self.sdk = FakeNuke()
        modules = patch.dict(sys.modules, {"nuke": self.sdk.utils})
        modules.start()
        self.addCleanup(modules.stop)
        self.backend = NukeDispatcherBackend()

    def test_module_without_deferred_api_is_unavailable(self):
        del self.sdk.utils.executeInMainThread
        self.assertFalse(self.backend.is_available())
        self.assertFalse(NukeHostAdapter().detect())

    def test_sync_api_absence_preserves_original_detection_and_error_policy(self):
        del self.sdk.utils.executeInMainThreadWithResult
        self.assertTrue(self.backend.is_available())
        with self.assertRaises(AttributeError):
            self.backend.run_sync(lambda: None)

    def test_main_thread_identity_is_core_behavior_without_nuke_specific_api(self):
        self.assertTrue(self.backend.is_main_thread())
        values = []
        worker = threading.Thread(target=lambda: values.append(self.backend.is_main_thread()))
        worker.start()
        worker.join(2)
        self.assertFalse(worker.is_alive())
        self.assertEqual(values, [False])

    def test_host_version_remains_unknown_in_existing_contract(self):
        self.assertIsNone(NukeHostAdapter().version())
