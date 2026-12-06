# Brief: rebuild the Part 3 talent-pool video around the new plan

From: the Part 3 session (hagetinomac-01). For: the film session (hagetinomac-c3). Date: 6 Dec 2026.

## Why
Part 3 on the case site (https://fmv-case-lukas.vercel.app/#talent) was rewritten. The current video `case-site/media/talent-pool.mp4` (58 s, made from `~/Documents/AI-HQ/fmv-case-videos/talent-pool/talent.html`) shows the old plan: intake → tags → Monday Claude pass → openness score → search → digest. The new plan has a **pocket CRM** and **four loops around one Attio record**, with founder **double opt-in**. The video should tell that story.

Source of truth for content: `case-site/talent_section.html` (read it first) and the tested prompt outputs in `talent/outputs/` (use their real text on screen).

## Deliverables (both, if time allows)
1. **Video:** replace `case-site/media/talent-pool.mp4` in place (same path, 16:9, 1920×1080, 55–65 s, H.264, keep it under ~15 MB). Same path means no code change on the site.
2. **HTML animation:** `case-site/media/talent-loops.html`, a self-contained page (no external requests except fonts) that plays the same story in the browser, loops, respects `prefers-reduced-motion`, and works when it is embedded in an iframe about 820 px wide. I'll embed it on the site.

## Look
Match the case site, not the old dark film: light grey `#f1f1f1` page, black 1px boxes, square corners, black blocks with white text, a single purple accent `#731fc5` for the flywheel arrows, Space Mono uppercase headings and Inter for body text. See `case-site/styles.css` and the four-loop SVG diagram in `talent_section.html`. Keep the energy up with fast cuts and type that snaps into place, but nothing flashy or playful.

## Storyline (about 60 s)
| Time | Beat | On screen (use this text) |
|---|---|---|
| 0–6 s | The problem | Six sources flow in. Four get a "manual step" tag (extension click, Slack bot tag, campaign check, referrals with no path). A coffee-cup icon: "Meetings → nothing". |
| 6–15 s | Pocket CRM (in-person meetings, pilot) | Calendar card "Coffee with Anna Keller, 15:00" ends → chat nudge "How was Anna? Hold to talk" → voice waveform → confirm card with the real text from `talent/outputs/4_pocket_memo.json` → `confirm_message`, ending "Left out 1 confidential remark. Save? ✓ / edit" → ✓. |
| 15–23 s | 01 Capture | Sources merge into one intake. Two duplicate records snap into one. Fields fill (title, employer, start date). Tags appear: function, domain, seniority, stage fit. |
| 23–31 s | 02 Freshness | Weekly chat read: a chat bubble becomes dated rows: `notice_period 2026-11-28`, `available_from 2027-03`, availability "in conversation". The label reads "never overwrites". |
| 31–39 s | 03 Signals | The openness score builds signal by signal, with old signals fading (half-life). A "monthly roles note" email gets a click, which becomes a signal. |
| 39–47 s | Search | Type `@talent cv engineers, industrial robotics, early-stage, Munich`. The read-back sentence from `talent/outputs/1_search_query.json` appears, then 3 ranked cards with why, timing and warm path. |
| 47–55 s | 04 Founders | Weekly update to Svenja with **anonymised** profiles ("Senior CV engineer, bin picking + ROS2, Munich, movable within 3 months"). Founder replies "1". FMV sends the candidate a one-line opt-in, the candidate says "yes", and only then does the name appear and the intro happen. The rating flows back as a purple arrow. |
| 55–62 s | The flywheel | The four-loop diagram assembles around "ATTIO TALENT PROFILE", and the purple ring runs once around. End line: "Capture. Freshness. Signals. Founders." |

## Rules
- All people and companies are fictional (Anna Keller, Lena Marquardt, Svenja / Krallo Robotics …). Add a small "Demo data, fictional" label.
- Nothing from a candidate's private remarks on screen (the founder update says "change at current employer", not the reason).
- No he/she for candidates in on-screen text.
- Only touch files under `case-site/media/` and `~/Documents/AI-HQ/fmv-case-videos/`. Don't edit `talent_section.html` or `build.py`. Tell hagetinomac-01 when it's done, and I'll wire up the embed and deploy.
