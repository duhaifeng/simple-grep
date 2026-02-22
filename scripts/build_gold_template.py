"""Generate a blank gold annotation template from a data file."""

import json
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 2:
        print("Usage: python build_gold_template.py <data.jsonl> [output.jsonl]")
        sys.exit(1)

    data_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("gold_template.jsonl")

    conversations: set[str] = set()
    with open(data_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                conversations.add(obj.get("conversation_id", ""))
            except json.JSONDecodeError:
                continue

    with open(out_path, "w", encoding="utf-8") as f:
        for cid in sorted(conversations):
            entry = {
                "query": "TODO: fill in query",
                "gold_evidence": [{"conversation_id": cid, "message_id": -1}],
            }
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(f"Template written to {out_path} ({len(conversations)} entries)")


if __name__ == "__main__":
    main()
