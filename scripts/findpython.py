"""Carry on in a Python that has numpy, when the one that was started doesn't.
`python3` can mean Apple's Python 3.9 or Homebrew's, depending on which folder comes first on the PATH. After a restart on
Dec 28, 2026 it was Apple's, and every script here stopped at `import numpy`.
Import this before numpy. It does nothing when numpy is there. Otherwise it starts the same script again, with the same
arguments and in the same process, in the first Python that has it."""
import os, shutil, subprocess, sys

try:
    import numpy  # noqa: F401
except ImportError:
    folders = os.environ.get("PATH", "").split(os.pathsep) + ["/opt/homebrew/bin", "/usr/local/bin"]
    found = dict.fromkeys(filter(None, (shutil.which("python3", path=f) for f in folders if f)))
    if os.path.isfile(sys.argv[0]) and not os.environ.get("VLOG_PYTHON_SWITCHED"):  # once only, so it can't go round in circles
        for py in found:
            if subprocess.run([py, "-I", "-c", "import numpy"], capture_output=True).returncode == 0:
                os.environ["VLOG_PYTHON_SWITCHED"] = "1"
                sys.stdout.flush(); sys.stderr.flush()
                os.execv(py, [py, "-I", *sys.argv])
    sys.exit(f"These scripts need numpy, and no Python here has it (looked at {', '.join(found) or 'none'}).\n"
             "To install it: brew install numpy")
os.environ.pop("VLOG_PYTHON_SWITCHED", None)  # the programs this one starts choose for themselves
