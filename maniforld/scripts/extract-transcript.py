#!/usr/bin/env python3
"""Turn a Claude Code session transcript (.jsonl) into two readable files.

  user_msgs.txt  every message the person typed, with its timestamp
  turns.txt      per turn: the message, the tools used (with descriptions), the final reply

Usage:
  python3 -I extract-transcript.py SESSION.jsonl OUT_DIR
Tool results and system reminders are skipped; uploads are kept as their file names only.
"""
import json, sys, os, collections

def text_of(content):
    if isinstance(content, str):
        return content
    parts = []
    for c in content or []:
        if isinstance(c, dict) and c.get("type") == "text":
            parts.append(c.get("text", ""))
    return "\n".join(parts)

def is_real_user(ev):
    if ev.get("type") != "user" or ev.get("isMeta") or ev.get("isCompactSummary"):
        return False
    c = ev.get("message", {}).get("content")
    if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
        return False
    t = text_of(c).strip()
    return bool(t) and not t.startswith("<system-reminder>") and not t.startswith("<local-command") \
        and not t.startswith("<command-") and not t.startswith("This session is being continued")

def main(path, out):
    os.makedirs(out, exist_ok=True)
    turns, cur = [], None
    tool_count = collections.Counter()
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if is_real_user(ev):
                cur = {"ts": ev.get("timestamp", ""), "user": text_of(ev["message"]["content"]).strip(),
                       "tools": [], "final": ""}
                turns.append(cur)
                continue
            if ev.get("type") != "assistant" or cur is None:
                continue
            for c in ev.get("message", {}).get("content", []) or []:
                if c.get("type") == "tool_use":
                    name = c.get("name", "?")
                    tool_count[name] += 1
                    desc = (c.get("input") or {}).get("description", "")
                    cur["tools"].append(f"{name}:{desc}" if desc else name)
                elif c.get("type") == "text" and c.get("text", "").strip():
                    cur["final"] = c["text"].strip()
    with open(os.path.join(out, "user_msgs.txt"), "w", encoding="utf-8") as f:
        for t in turns:
            f.write(f"[{t['ts']}] {t['user']}\n\n")
    with open(os.path.join(out, "turns.txt"), "w", encoding="utf-8") as f:
        for i, t in enumerate(turns):
            f.write(f"##### T{i} {t['ts']}\nUSER: {t['user']}\n")
            f.write(f"TOOLS({len(t['tools'])}): " + " | ".join(t["tools"]) + "\n")
            f.write("FINAL: " + t["final"] + "\n\n")
    with open(os.path.join(out, "tool-counts.txt"), "w", encoding="utf-8") as f:
        for k, v in tool_count.most_common():
            f.write(f"{v}\t{k}\n")
    print(f"{len(turns)} turns, {sum(tool_count.values())} tool calls -> {out}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
