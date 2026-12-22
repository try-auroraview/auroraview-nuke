"""Run no-SDK contract checks against pinned public Core source."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import sys
import unittest
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", required=True, type=Path)
    parser.add_argument("--installed", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    core_python = args.core.resolve() / "python"
    sys.path.insert(0, str(core_python))
    os.environ["AURORAVIEW_DISABLE_WARMUP"] = "1"
    for directory in ("src", "tests", "scripts"):
        for path in sorted((root / directory).rglob("*.py")):
            source = path.read_text(encoding="utf-8")
            if sys.version_info >= (3, 8):
                ast.parse(source, filename=path.name, feature_version=7)
            else:
                ast.parse(source, filename=path.name)
    paths = [str(core_python)]
    if not args.installed:
        sys.path.insert(0, str(root / "src"))
        paths.insert(0, str(root / "src"))
    os.environ["PYTHONPATH"] = os.pathsep.join(paths)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    from auroraview.utils.thread_dispatcher import registry

    dispatcher_source = Path(registry.__file__).resolve()
    assert dispatcher_source == core_python / "auroraview/utils/thread_dispatcher/registry.py"
    print("Gate: Core source with mocked Nuke scheduling")
    print("Python runtime: " + sys.version.split()[0])
    suite = unittest.defaultTestLoader.discover(str(root / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    accepted = result.testsRun > 0 and result.wasSuccessful() and not result.skipped
    report = {
        "accepted": accepted,
        "python": sys.version.split()[0],
        "tests": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "skips": len(result.skipped),
        "installed_adapter": args.installed,
        "source_core": os.environ.get("AURORAVIEW_CORE_REVISION"),
        "dispatcher_sha256": hashlib.sha256(dispatcher_source.read_bytes()).hexdigest(),
        "real_nuke": False,
        "native_webview": False,
        "published_core_dependency": False,
    }
    print("RESULT_JSON=" + json.dumps(report, sort_keys=True))
    return 0 if accepted else 1


if __name__ == "__main__":
    sys.exit(main())
