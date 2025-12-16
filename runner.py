import subprocess
import tempfile
import os
import time
from typing import Dict, Any

# -----------------------------
# Simple safety check
# -----------------------------
BANNED_TOKENS = [
    "import os",
    "import subprocess",
    "import socket",
    "import requests",
    "eval(",
    "exec(",
    "__import__",
    "open(",
]

def is_code_safe(code: str) -> bool:
    """
    Check for banned tokens. Returns False if any are found.
    """
    lower = code.lower()
    return not any(tok in lower for tok in BANNED_TOKENS)

# -----------------------------
# Run Python code safely
# -----------------------------
def run_python_code(code: str, timeout: int = 8) -> Dict[str, Any]:
    """
    Save code to a temp file and run it in a subprocess.
    Returns a dictionary with stdout, stderr, returncode, etc.
    """
    if not is_code_safe(code):
        return {
            "returncode": -1,
            "stdout": "",
            "stderr": "Code contains unsafe tokens",
            "error": "unsafe code",
        }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        fname = f.name

    start = time.time()
    try:
        proc = subprocess.run(
            ["python", fname],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        took = time.time() - start
        return {
            "returncode": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "took_seconds": round(took, 3),
            "error": None,
        }
    except subprocess.TimeoutExpired:
        return {
            "returncode": -2,
            "stdout": "",
            "stderr": f"Timeout after {timeout} seconds",
            "took_seconds": timeout,
            "error": "timeout",
        }
    finally:
        try:
            os.remove(fname)
        except Exception:
            pass
