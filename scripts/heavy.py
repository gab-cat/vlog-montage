"""One heavy video job at a time on this Mac, and fewer at once when it is already busy.
Two edits running side by side took three times as long as one (Dec 20, 2026: a draft went from 59 s to 198 s), and this Mac
has 16 GB that other projects use too.

In a script:   import heavy; heavy.turn("prep"); n = heavy.workers(4)
In a shell:    python3 -I heavy.py render <command ...>      waits for its turn, then runs the command
turn() waits until no other heavy job of ours runs and keeps the turn until the process ends, also after a crash.
VLOG_NO_QUEUE=1 skips the waiting."""
import fcntl, os, pathlib, subprocess, sys, time

LOCK = pathlib.Path.home() / ".cache/vlog-montage/heavy.lock"
_held = None


def turn(name):
    """Wait for the heavy-job turn, then run at a slightly lower priority, so the rest of the Mac stays usable."""
    global _held
    if _held or os.environ.get("VLOG_NO_QUEUE"):
        return
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    fh = open(LOCK, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        fh.seek(0); print(f"{name} is waiting for another video job: {fh.read().strip() or 'unknown'}", flush=True)
        t = time.time(); fcntl.flock(fh, fcntl.LOCK_EX); print(f"{name} waited {time.time() - t:.0f} s", flush=True)
    fh.truncate(0); fh.write(f"{name} in {os.getcwd()}, process {os.getpid()}, since {time.strftime('%H:%M')}"); fh.flush()
    _held = fh
    os.nice(5)


def busy():
    """0 when the Mac has room, 1 when its cores are taken, 2 when it is short of memory."""
    try:
        level = int(subprocess.run(["sysctl", "-n", "kern.memorystatus_vm_pressure_level"], capture_output=True, text=True).stdout)
    except ValueError:
        level = 1
    return 2 if level >= 2 else 1 if os.getloadavg()[0] > (os.cpu_count() or 8) else 0


def workers(most):
    """How many jobs to run at once: `most` on a free Mac, half when it's busy, one when memory is short."""
    return max(1, [most, most // 2, 1][busy()])


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    turn(sys.argv[1])
    sys.exit(subprocess.run(sys.argv[2:]).returncode)  # stays alive, because the turn belongs to this process
