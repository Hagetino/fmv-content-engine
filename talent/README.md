# Talent pool: prompts (Part 3 bonus)

Three Claude prompts behind the talent-pool concept on the case site. All sample data is fictional.

| Prompt | Loop it runs | Input → output |
|---|---|---|
| `prompts/1_search_query.md` | Search | Plain-language request → hard filters, soft preferences, a semantic line, and a read-back sentence |
| `prompts/2_chat_signals.md` | Freshness | A week of synced LinkedIn, WhatsApp and email with one person → dated signal rows, availability and available-from |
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
