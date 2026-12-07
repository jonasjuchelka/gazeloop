"""Safe helpers that never touch the running Chalk job (no function registration).

  python gazeloop/chalk/gaze_tools.py status   -> phone alerts so far
  python gazeloop/chalk/gaze_tools.py logs     -> log, error and format report from the Chalk volume
  python gazeloop/chalk/gaze_tools.py fetch    -> results.tar.gz -> gazeloop/results (when DONE)
"""
import json
import os
import subprocess
import sys
import tarfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPIC = os.environ.get("GAZE_TOPIC", "gazeloop-jj-c225e182")
RUN = os.environ.get("GAZE_RUN", "opus")
VOL = f"chalk://hypoloop-cache/gaze_{RUN}"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "status"
    if mode == "status":
        for line in urllib.request.urlopen(f"https://ntfy.sh/{TOPIC}/json?poll=1&since=all", timeout=20).read().decode().splitlines():
            m = json.loads(line)
            if m.get("event") == "message":
                print(f"- {m.get('title', '')}: {m.get('message', '')[:300]}")
    elif mode == "logs":
        out = os.path.join(ROOT, "results", "out")
        os.makedirs(out, exist_ok=True)
        for f in ("log.txt", "error.txt", "format_report.md"):
            subprocess.run(["chalk", "volume", "cp", f"{VOL}/out/{f}", os.path.join(out, f)], capture_output=True)
        for f in ("log.txt", "error.txt"):
            p = os.path.join(out, f)
            if os.path.exists(p):
                print(f"== {f}\n" + open(p).read()[-3000:])
    elif mode == "fetch":
        os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
        local = os.path.join(ROOT, "results", "results.tar.gz")
        r = subprocess.run(["chalk", "volume", "cp", f"{VOL}/results.tar.gz", local])
        if r.returncode != 0 or not os.path.exists(local):
            print("Not ready yet. Check: python gazeloop/chalk/gaze_tools.py status")
            return
        with tarfile.open(local) as t:
            t.extractall(os.path.join(ROOT, "results"))
        print(open(os.path.join(ROOT, "results", "out", "results.md")).read())
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
