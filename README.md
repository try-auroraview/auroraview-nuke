# AuroraView Nuke

**Breaking change.** This branch uses the public host package API from
[Core #603](https://github.com/try-auroraview/auroraview/pull/603).
The package targets the next Core patch release, 0.5.24. Until a compatible
wheel ships, use the pinned Core source for development and verification.
Core 0.5.23 and earlier lack this API.

Nuke dispatcher and host metadata extracted from public AuroraView history.
Version `0.0.0.dev2` is a local development candidate; no package release or
real Nuke acceptance is claimed.

## Dependency and behavior

The sole runtime dependency is `auroraview>=0.5.24,<0.6.0`; Python 3.7+ is
supported by this pure Python package. Core retains the host/renderer contracts,
registries, Qt integration, WebView bridge, dispatcher ABC and wrappers.
Nuke supplies its own `nuke` SDK module. This package never vendors Core, Qt,
a renderer or a native binary.

## Register the adapter

Remove
startup code that adds a second dispatcher named `Nuke`. Activate the package
on the owner thread before creating views.

~~~python
from auroraview.adapter import get_host_package, get_host_registry
from auroraview_nuke import register

register()
pair = get_host_package("nuke")
assert pair.host.spec is not None and pair.dispatcher.spec is not None
hosts = get_host_registry()
metadata = hosts.catalog("nuke")                  # No SDK probe
availability = hosts.catalog("nuke", probe=True)  # Current interpreter only
~~~

A `registered` row describes the adapter. Check for `detected` before scheduling
work. Importing the package has no registration side effects. Registration
uses the standard `nuke` host and `Nuke` dispatcher slots. It keeps one entry
per slot and invalidates cached selection without probing any SDK. If another
plugin owns a slot, has changed the priority, or has registered the adapter
class under another name, `register()` raises `RuntimeError` before replacing
either entry. Resolve the conflict in the host startup configuration.

The dispatcher delegates deferred work to `nuke.executeInMainThread` and
synchronous calls to `nuke.executeInMainThreadWithResult`. Detection checks
the deferred API. An incomplete SDK can still fail a synchronous call.
Parent discovery and native docking require separate host validation.

## Verification

Set `AURORAVIEW_TEST_PYTHON` to an existing interpreter and
`AURORAVIEW_CORE_SOURCE` to a supported Core checkout. CI pins its source revision separately from the historical extraction.
Development dependencies are installed into task-local environments, never
globally. Recipes select the actual requested interpreter, disable tool auto
installation, and use portable paths.

```sh
vx just check
vx just package-check
```

| Gate | Evidence and limit |
| --- | --- |
| Source | Core registry source path and digest, Python 3.7 grammar, queued fake Nuke delegates, import orders, actual registry priorities and replacement behavior |
| Installed package | Wheel/sdist metadata, MIT license, payload identity and isolated adapter install using explicitly pinned source Core |
| Official Core wheel | Installed adapter, native Core import, and API tests without Core source injection |
| Real Nuke/native bridge | Not run: requires actual host versions, owner thread, parent/dock behavior, JS round trips, close/restart and deadlines before release |

`scripts/published_smoke.py --core-wheel <official-wheel> --core-sha256 <sha256>`
installs existing wheels in a new local environment. It never downloads a Core
wheel or accepts a missing native import as success. Supply a Python 3.7
`typing_extensions` wheel alongside Core when needed. CI's separate Windows
released-Core jobs check that 0.5.23 is rejected until the required release
is available, then run the installed API suite against that release.
Source jobs cover Windows and Linux with Python 3.7, 3.11 and 3.12.
CI has read-only permissions and no publisher, host license or secret setup.

The historical `migration/manual/test_nuke_ipc.py` skips without Nuke and
requires clicking its UI button; it is preserved as optional manual evidence,
excluded from automated contract gates. Its existence is not a native pass.

## Public history

The original extraction used main `11b3a29ad95a46cb22aaa604614de16da16bfc22`, with 1,623
ancestors and nine retained commits after filtering. The precise whitelist is
the MIT license, monolithic dispatcher predecessor, current Nuke dispatcher,
shared host-adapter source and Nuke IPC test. Current host source is narrowed to
Nuke; historical shared code remains in filtered Git history for attribution.
`migration/commit-map.txt` maps original commits to rewritten hashes; zero
hashes indicate pruned commits. The retained filtered HEAD can differ from the
source tip because later commits change none of the selected paths.

`scripts/extract_history.py` reproduces the filter from a complete local public
clone into a new destination. It refuses overwrites, validates the pinned source
and cloned HEAD before filtering, and verifies the expected filtered result.
It neither modifies the source clone nor commits, publishes or pushes.

Core issue numbers and release tags remain at
[Core issues](https://github.com/try-auroraview/auroraview/issues) and
[Core releases](https://github.com/try-auroraview/auroraview/releases).
This package has rewritten, filtered history and copies neither GitHub issues
nor Core release tags. See `PROVENANCE.json` for source hashes and mappings.
