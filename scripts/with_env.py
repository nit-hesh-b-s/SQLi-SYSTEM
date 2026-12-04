"""Run a command with ignored local test credentials; do not print values."""

import json
import os
from pathlib import Path
import subprocess
import sys

os.environ.update(json.loads(Path(".tools/test-env.local.json").read_text()))
os.environ["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
raise SystemExit(subprocess.call(sys.argv[1:]))
