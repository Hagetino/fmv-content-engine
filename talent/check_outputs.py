"""Checks the prompt outputs for the rules the prompts must keep. Exit 1 on any failure."""
import json, re, sys
fails = []
pron = re.compile(r"\b(she|he|her|his|him|hers)\b", re.I)
for f in ["outputs/2_chat_signals.json", "outputs/3_founder_update.txt", "outputs/4_pocket_memo.json"]:
    if pron.search(open(f).read()): fails.append(f"guessed pronoun in {f}")
memo = open("outputs/4_pocket_memo.json").read().lower()
if re.search(r"divorce|stress", memo): fails.append("private life reached the record")
if re.search(r"struggl|going poorly|round is", memo): fails.append("confidential remark about another company was stored")
sig = json.load(open("outputs/2_chat_signals.json"))
if any(s["type"] == "in_process_elsewhere" for s in sig["signals"]) and sig["availability"] == "open":
    fails.append("in process elsewhere but availability open")
upd = open("outputs/3_founder_update.txt").read()
if "folded into" in upd.split("Reviewer notes")[0]: fails.append("candidate's remark about employer forwarded to founder")
msg = upd.split("Reviewer notes")[0]
if "their yes" not in msg: fails.append("no consent line for the founder")
for name in ["Lena Marquardt", "Halvor", "Wei Zhang", "Graspwise"]:
    if name in msg: fails.append(f"{name} shown to founder without consent")
print("\n".join("FAIL: " + f for f in fails) or "PASS: all checks")
sys.exit(1 if fails else 0)
