"""Write a temporary, entirely invented pair of competing translations."""

import csv

from .panel_inputs import source_hash


def fixture(folder):
    examples = [
        (31, "North", "Snow fell all night.", "It snowed until dawn."),
        (11, "East", "The train is late.", "Our train is delayed."),
        (42, "West", "Ring the bell twice.", "Sound the chime two times."),
        (12, "East", "Close the door.", "Shut the door behind you."),
        (13, "East", "Two birds flew away.", "A pair of birds took flight."),
        (21, "South", "Take the short path.", "Follow the shortcut."),
        (32, "North", "Wait.", "Stay at the station until the next train arrives."),
        (41, "West", "Blue, green and red.", "Red, green and blue."),
    ]
    rows = [{"id": i, "chapter": g, "de": f"fixture-{i}", "en": a} for i, g, a, _ in examples]
    files = {k: folder / (k + ".csv") for k in ("second", "baseline", "candidate")}
    with files["second"].open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "chapter", "source_sha256", "lineage", "version", "reference"])
        for i, g, _, b in reversed(examples):
            writer.writerow([i, g, source_hash(f"fixture-{i}"), "beta", "v1", b])
    for key in ("baseline", "candidate"):
        with files[key].open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "prediction"])
            for i, _, a, b in examples:
                if key == "baseline":
                    text = b if i in (21, 41) else a
                    writer.writerow([i, "Ring the bell." if i == 42 else text])
                else:
                    writer.writerow([i, "" if i == 32 else a if i == 11 else b])
    return dict(rows=rows, synthetic=True, **files)
