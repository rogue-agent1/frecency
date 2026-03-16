#!/usr/bin/env python3
"""Frecency-based item ranking (frequency + recency)."""
import json, time, argparse, os
DB = os.path.expanduser("~/.frecency.json")
def load(): return json.load(open(DB)) if os.path.exists(DB) else {}
def save(d): json.dump(d, open(DB, "w"), indent=2)
def score(entry):
    age = time.time() - entry["last"]
    decay = 0.5 ** (age / 86400)  # half-life = 1 day
    return entry["count"] * decay
def main():
    p = argparse.ArgumentParser(description="Frecency ranking")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("list")
    a = sub.add_parser("touch"); a.add_argument("item")
    a = sub.add_parser("query"); a.add_argument("prefix", nargs="?", default="")
    sub.add_parser("reset")
    args = p.parse_args()
    db = load()
    if args.cmd == "touch":
        e = db.setdefault(args.item, {"count": 0, "last": 0})
        e["count"] += 1; e["last"] = time.time(); save(db)
    elif args.cmd in ("list", "query"):
        pre = getattr(args, "prefix", "")
        items = [(k, score(v)) for k, v in db.items() if k.startswith(pre)]
        for k, s in sorted(items, key=lambda x: -x[1]):
            print(f"{s:8.2f}  {k}")
    elif args.cmd == "reset": save({}); print("Reset")
if __name__ == "__main__": main()
