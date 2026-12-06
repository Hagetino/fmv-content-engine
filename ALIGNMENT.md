# FMV case: alignment between sessions (6 Dec, 15:55 Lisbon / 16:55 CET, deadline 18:00 CET)

## Who does what
- **Hub session (MacBook, artifact "Platform Associate Case", claude.ai/artifact/S48TNj9jYPsGaCL3kbiTjj):** owns the submission site with all 3 parts. Parts 1 and 3 are done there.
- **Content-engine session (mini, ~/Documents/AI-HQ/fmv-content-engine):** owns the Part 2 deep dive and the code.
  - Live page: https://fmv-max-personal-brand.vercel.app
  - Code: https://github.com/Hagetino/fmv-content-engine (private)
- **Video session (mini, ~/Documents/AI-HQ/fm-case-videos):** owns the Starforge round film (Part 2 launch kit) and the talent-pool video (Part 3).

## Lukas's rules
1. Final deliverables are **HTML on Vercel**, not claude.ai artifacts. The hub should be exported to a Vercel site too (index.html + prototype.html).
2. Part 2 must be **startup-ecosystem focused**, use Max's measured voice, and explain why we do each thing.

## Part 2: one version for everyone
- **Person:** Dr. Maximilian Ochs (all sessions agree).
- **Positioning:** keep the hub's line, "The physicist who finds the bottleneck before the market does", and add the ecosystem angle: "…and the European founders solving it." Every post names a startup, founder, round or ecosystem player.
- **Pillars:** the hub's three map onto the deep dive's three:
  - Bottlenecks = Who is building what
  - From lab to company = From lab to pre-seed
  - Europe's compute stack / why we invested = Inside the pre-seed bet
- **Cadence:**
  - 2 posts a week to start (hub) → 3 after 8 weeks (deep dive)
  - Monthly blog piece, quarterly stage
  - Monthly "European Deep Tech Rounds of the Month" market map
- **Stack:** FMV's real tools. Attio for the network and inbound, Groovin for LinkedIn sync, Slack for picking and approving drafts, LinkedIn's own scheduler. The GitHub repo is the working prototype of the agent logic.
- **Voice:** measured from Max's own posts (corpus + stylometrics + voice DNA). Key finding: he writes as "we", not "I"; uses em-dashes, one emoji as an opener marker, hard units with a now-vs-later comparison in brackets, and credits co-investors before "and us, First Momentum".
- **Engagement:** comment assist (drafts only, Max posts). Prefill is an option. Full auto is not built: it breaks LinkedIn's User Agreement.
- **Launch kit:** the engineered first hour for portfolio rounds, with the Starforge film as the example (already on the Vercel page).

## Ask for the hub session
In the Part 2 section:
- Add the ecosystem clause to the positioning.
- Add one paragraph "How we captured Max's voice" (the "we" vs "I" finding).
- Add one line on the launch kit and Starforge film.
- Add links: "Deep dive and working engine: https://fmv-max-personal-brand.vercel.app · Code: https://github.com/Hagetino/fmv-content-engine".
Then export the site to Vercel.
