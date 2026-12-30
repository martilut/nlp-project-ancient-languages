from pathlib import Path
import time


def monitor():
    p = Path("/content/progress.log")
    for _ in range(24):
        lines = p.read_text().splitlines()
        if lines[-1].endswith("DONE") or any("Error:" in s for s in lines[-3:]):
            break
        time.sleep(5)
    print("\n".join(lines[-5:]))


monitor()
