#!/bin/bash
# Runs the four talent-pool prompts on the fictional samples with the Claude CLI and checks the outputs.
cd "$(dirname "$0")"
run(){ claude -p --model sonnet "$(cat prompts/$1)

INPUT:
$(cat samples/$2)" < /dev/null > outputs/$3; }
run 1_search_query.md query.txt 1_search_query.json &
run 2_chat_signals.md conversation.txt 2_chat_signals.json &
run 3_founder_update.md founder_input.json 3_founder_update.txt &
run 4_pocket_memo.md memo.json 4_pocket_memo.json &
wait
fail=0
for f in outputs/3_founder_update.txt outputs/4_pocket_memo.json; do
  grep -qwiE "she|he|her|his|him|hers" $f && { echo "FAIL: guessed pronoun in $f"; fail=1; }
done
grep -qiE "divorce|stress" outputs/4_pocket_memo.json && { echo "FAIL: private life reached the record"; fail=1; }
python3 -c "
import json,sys;d=json.load(open('outputs/4_pocket_memo.json'))
shared=json.dumps([{k:v for k,v in p.items() if k!='private_notes'} for p in d['people']])+d['confirm_message']
sys.exit(1 if 'struggl' in shared.lower() or \"helion's next round\" in shared.lower() else 0)" || { echo "FAIL: off-record fact in shared fields"; fail=1; }
[ $fail = 0 ] && echo "PASS: all checks"
