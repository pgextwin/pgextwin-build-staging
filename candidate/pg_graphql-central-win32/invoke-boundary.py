#!/usr/bin/env python3
"""Use the exact existing central-package execution boundary, never a release/finalizer."""
import importlib
import json
from pathlib import Path
import sys

infra, extra, script, root, *args = sys.argv[1:]
sys.path.insert(0, str(Path(infra).resolve()))
package = importlib.import_module("central-package")
extra_values = json.loads(Path(extra).read_text(encoding="utf-8")) if extra != "-" else None
result = package.run_adapter_script(
    script, args, extension_root=root, extra_values=extra_values, timeout=1800)
sys.stdout.write(result.stdout)
sys.stderr.write(result.stderr)
sys.exit(result.returncode)
