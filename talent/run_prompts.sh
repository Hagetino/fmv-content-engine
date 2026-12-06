#!/bin/bash
# Runs the three talent-pool prompts on the fictional samples with the Claude CLI.
# Usage: ./run_prompts.sh   (writes outputs/*)
cd "$(dirname "$0")"
run(){ claude -p --model sonnet "$(cat prompts/$1)

INPUT:
$(cat samples/$2)" < /dev/null > outputs/$3; }
run 1_search_query.md query.txt 1_search_query.json &
run 2_chat_signals.md conversation.txt 2_chat_signals.json &
run 3_founder_update.md founder_input.json 3_founder_update.txt &
wait
grep -nwiE "she|he|her|his|him|hers" outputs/3_founder_update.txt && echo "FAIL: gendered pronoun in founder update" || echo "PASS: no guessed pronouns"
