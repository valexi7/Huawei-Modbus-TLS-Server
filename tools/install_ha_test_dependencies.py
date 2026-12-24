#!/usr/bin/env python3
"""Install the Home Assistant test dependencies under Home Assistant's own pins.

``pytest-homeassistant-custom-component`` pins ``homeassistant`` but not the
libraries Home Assistant only constrains in ``package_constraints.txt``, such as
``habluetooth``. A plain ``pip install`` therefore picks up releases that the
pinned Home Assistant version does not support. This script installs the test
package and the manifest requirements under the constraints file shipped in the
matching Home Assistant wheel.
"""

from __future__ import annotations

import json
import subprocess
import sys
from importlib import invalidate_caches
from importlib.metadata import distribution, requires
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "custom_components" / "huawei_emma_management" / "manifest.json"
TEST_PACKAGE = "pytest-homeassistant-custom-component"


def _pip_install(*arguments: str) -> None:
    subprocess.run([sys.executable, "-m", "pip", "install", *arguments], check=True)
    invalidate_caches()


def main() -> None:
    _pip_install("--no-deps", TEST_PACKAGE)
    home_assistant = next(
        requirement
        for requirement in requires(TEST_PACKAGE) or []
        if requirement.startswith("homeassistant==")
    )
    _pip_install("--no-deps", home_assistant)
    constraints = distribution("homeassistant").locate_file(
        "homeassistant/package_constraints.txt"
    )
    requirements = json.loads(MANIFEST.read_text())["requirements"]
    _pip_install(TEST_PACKAGE, *requirements, "-c", str(constraints))


if __name__ == "__main__":
    main()
