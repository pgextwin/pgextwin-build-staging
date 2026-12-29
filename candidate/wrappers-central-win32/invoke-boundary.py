#!/usr/bin/env python3
"""Call the unmodified, fixed Build execution boundary; never a formal package entry."""
import importlib.util
import json
from pathlib import Path
import sys

def main():
    infra, extra_file, script, root, *args = sys.argv[1:]
    scripts = Path(infra).resolve() / "scripts"
    sys.path.insert(0, str(scripts))
    spec = importlib.util.spec_from_file_location("central_package", scripts / "central-package.py")
    package = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = package
    spec.loader.exec_module(package)
    extra = json.loads(Path(extra_file).read_text(encoding="utf-8-sig")) if extra_file != "-" else None
    result = package.run_adapter_script(script, args, extension_root=root, extra_values=extra, timeout=1800)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())
