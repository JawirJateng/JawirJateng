"""Fetch a data snapshot, so the page can be rebuilt offline and in tests."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import build

OUT = ROOT / "tests" / "fixtures" / "snapshot.json"


def main():
    snapshot = build.collect()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snapshot, indent=1), encoding="utf-8")
    print("snapshot", OUT)
    print("repos", len(snapshot["repos"]),
          "days", len(snapshot["calendar"]["days"]),
          "commits", snapshot["commits"],
          "prs", snapshot["pull_requests"],
          "source", snapshot["calendar"]["source"])


if __name__ == "__main__":
    main()
