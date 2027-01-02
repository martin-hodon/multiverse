#!/usr/bin/env python3
"""heavy.py -- runs a command that may take gigabytes, so that several at once never fill the computer's memory:

    python3 code/tools/heavy.py node test/supportcheck.mjs lion-gate

It waits for one of the SLOTS and until ROOM gigabytes are free, then runs the command in a scope of its own (systemd) that
may hold CAP gigabytes at most: one that wants more is ended alone, not the terminal with everything in it. First come,
first served; the command's exit code is passed on. HEAVY_CAP=GB sets another cap. pshot.py and cshot.py wait for the same
room and start their browser the same way (`slot`, `scoped`).
"""
import fcntl, os, shutil, subprocess, sys, time

LOCK = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "temp", "heavy.lock")
SLOTS, ROOM, CAP, SETTLE = 2, 9, 8, 12   # (of 32 GB: two at 8 beside the system, the user's own programs and the small tools)


def free():
    """gigabytes a new program can have"""
    return next(int(l.split()[1]) for l in open("/proc/meminfo") if l.startswith("MemAvailable")) / 2 ** 20


def slot(room=ROOM):
    """waits for a slot and for room -> the locked file: closed (or the program gone), the slot is free again. One at a time
    holds the turn and looks, the others queue behind it; SETTLE seconds pass between two starts, so that what was just
    started has taken its memory before the next one looks"""
    last = LOCK + ".last"
    with open(LOCK + ".turn", "w") as turn:
        fcntl.flock(turn, fcntl.LOCK_EX)
        while True:
            rested = not os.path.exists(last) or time.time() - os.path.getmtime(last) > SETTLE
            for k in range(SLOTS) if rested and free() > room else ():
                f = open(f"{LOCK}.{k}", "w")
                try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError: f.close(); continue
                open(last, "w").close(); os.utime(last)
                return f
            time.sleep(1)


def scoped(cmd, cap=CAP):
    """the command in a memory scope of its own"""
    if not shutil.which("systemd-run"): return cmd
    return ["systemd-run", "--user", "--scope", "--quiet", "--collect", "-p", f"MemoryMax={cap}G", "-p", "MemorySwapMax=1G", *cmd]


if __name__ == "__main__":
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    held = slot()
    sys.exit(subprocess.call(scoped(sys.argv[1:], os.environ.get("HEAVY_CAP", CAP))))
