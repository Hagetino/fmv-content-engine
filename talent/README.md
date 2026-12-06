# Talent pool: prompts (Part 3 bonus)

Four Claude prompts behind the talent-pool concept on the case site. All sample data is fictional.

| Prompt | Loop it runs | Input → output |
|---|---|---|
| `prompts/1_search_query.md` | Search | Plain-language request → hard filters, soft preferences, a semantic line, and a read-back sentence |
| `prompts/2_chat_signals.md` | Freshness | A week of synced LinkedIn, WhatsApp and email with one person → dated signal rows, availability and available-from |
| `prompts/4_pocket_memo.md` | Capture (pocket CRM) | Voice memo after a meeting → facts, expertise, asks, offers, signals, follow-ups, a chat confirmation |
| `prompts/3_founder_update.md` | Founder | Role brief, past ratings and ranked candidates → a weekly update of 5 people at most, with reviewer notes |

Run `./run_prompts.sh` (needs the `claude` CLI). Outputs land in `outputs/`.

## The prompt loop (6 Dec 2026)
1. **v1**: the founder update guessed pronouns from names ("She" for Wei Zhang) and invented a comparison ("more hands-on than Tobias"). See `outputs/3_founder_update.v1.txt`.
2. **v2**: added "never guess gender" and "compare only by quoting the founder's own comment". The invented comparison was gone, but "her" and "his" were still there for Lena and Lars (`v2.txt`).
3. **v3**: made it a hard rule with a self-check, and added an automatic pronoun check to `run_prompts.sh`. It passes. It also lists who it left out and what the reviewer should check.

The signals prompt left out a private detail in the sample on its own ("kids in school here" did not reach the profile). It turned "3-month notice" into `available_from: 2027-03`.

## Prompt 4: the pocket CRM (added later the same day)
`prompts/4_pocket_memo.md` turns a voice memo sent after a meeting into Attio updates: facts, expertise, asks and offers, signals, follow-ups with dates, research requests and a short confirmation for the chat.
1. **v1** (`outputs/4_pocket_memo.v1.json`): the private detail in the sample (a divorce) was dropped correctly. But "between us" marked the whole person private, which hid the useful ask and offer from the team. A research request also said "he".
2. **v2**: off the record now applies to one statement, which goes to `private_notes` that only the sender sees. Everything else stays shared, and pronouns are a hard rule. `run_prompts.sh` now also fails if a private detail or an off-record fact reaches a shared field.

## Round after the external grader (same day)
A fresh grading agent scored Part 3 at 36/60 and flagged privacy gaps in the prompts. Fixes:
- **Founder update (v4):** never passes on what a candidate said about their employer (only "change at current employer, 3 weeks ago"), and says a 1 means FMV asks the person first (double opt-in).
- **Pocket memo (v3):** confidential information about another company is never stored, not even privately; the confirmation says "left out 1 confidential remark".
- **Chat signals:** "in process elsewhere" now sets availability to `in_conversation`, so the samples agree with each other.
- `check_outputs.py` tests all of these rules after every run.

## Round 2 after the grader
- **Founder update (v5):** founders see anonymised profiles (Profile A, B…, no name and no employer name) unless the candidate already agreed to be shown. Names come only after the candidate's yes. Timing is a band ("movable within 3 months"), and past ratings are used only when a profile field answers the founder's own comment.
- **Chat signals:** no-pronoun rule added; `check_outputs.py` now checks all three text outputs and fails if a candidate without consent is named to a founder.
