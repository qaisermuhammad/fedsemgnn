#!/usr/bin/env python3
"""
Add two guards to the installed EdgeSimPy 1.1.0 package.

Without them, FedSemGNN workloads stop after the first step:
  - User.step() raises KeyError when an application has no access pattern.
  - EdgeServer.step() raises IndexError when no registry holds a layer.

Usage (inside the project's virtual environment):
    python tools/patch_edgesimpy.py

The script is safe to run more than once.
"""
import importlib.util
import sys
from pathlib import Path

# file: (original line, guard to insert before it, markers showing it is already guarded)
PATCHES = {
    "components/user.py": (
        "            last_access = self.access_patterns[str(app.id)].history[-1]\n",
        "            if str(app.id) not in self.access_patterns or not self.access_patterns[str(app.id)].history:\n"
        "                continue\n",
        ("if str(app.id) not in self.access_patterns", "if app_key in self.access_patterns"),
    ),
    "components/edge_server.py": (
        '            registry = registries_with_layer[0]["object"]\n',
        "            if not registries_with_layer:\n"
        "                continue\n",
        ("if not registries_with_layer:", "if registries_with_layer:"),
    ),
}


def patch_file(path, target, guard, markers):
    """Patch one file. Returns False if the expected code is not found."""
    source = path.read_text(encoding="utf-8")
    if any(marker in source for marker in markers):
        print(f"Already patched: {path}")
        return True
    if source.count(target) != 1:
        print(f"Not patched, unexpected contents (EdgeSimPy 1.1.0 is required): {path}")
        return False
    path.write_text(source.replace(target, guard + target), encoding="utf-8")
    print(f"Patched: {path}")
    return True


def main():
    spec = importlib.util.find_spec("edge_sim_py")
    if spec is None or not spec.submodule_search_locations:
        print("EdgeSimPy is not installed in this Python environment.")
        return 1
    package = Path(list(spec.submodule_search_locations)[0])
    results = [patch_file(package / name, *patch) for name, patch in PATCHES.items()]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
