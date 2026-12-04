"""Load only trusted local artifacts with a separately pinned SHA-256."""

from pathlib import Path
import hashlib
import joblib
import io
import threading
from collections import OrderedDict

_cache = OrderedDict()
_lock = threading.Lock()


def load_verified(path: Path, expected_sha256: str):
    content = path.read_bytes()
    if not expected_sha256 or hashlib.sha256(content).hexdigest() != expected_sha256:
        raise ValueError("model digest mismatch")
    # joblib is executable serialization; only locally trained, trusted artifacts are supported.
    with _lock:
        if expected_sha256 not in _cache:
            _cache[expected_sha256] = joblib.load(io.BytesIO(content))
            if len(_cache) > 2:
                _cache.popitem(last=False)
        return _cache[expected_sha256]
