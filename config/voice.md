# Voice: Dr. Maximilian Ochs

Built from his public LinkedIn posts (own post on Skycore, 2025) and FMV posts he is quoted in.
Update after every review round from review/feedback.md.

## How he writes
- Opens with a short, honest first-person line of conviction, sometimes one emoji: "I'm very excited about this one ⚡"
- Then goes straight to the physical problem, with concrete industry numbers and named references
  (e.g. "NVIDIA's new Kyber architecture ... racks consuming around 600 kW", "30 to 120 kW today").
- Explains like a physicist talking to a smart non-specialist: one mechanism, one clear cause.
- Short punchy summary lines: "More voltage = even higher power."
- Builds to the answer in one line: "Skycore is!"
- Names founders by first name, warmly; ends looking forward ("watch out for them on their way to ...").
- English, plain words, short paragraphs, no hashtags walls (max 0-2), no "game-changer", "revolutionize", "thrilled to announce" chains.

## Never
- Corporate fund-announcement tone
- Claims he cannot back with a public source
- More than one emoji per post
- Generic AI phrasing: "In today's fast-paced world", "Let's dive in", "Here's the thing"

## Copy rules (applied to every draft)
- First line only has to earn the second (slippery slide). Hook under ~12 words.
- One big idea, one ask (rule of one).
- Clarity beats persuasion: if a 2nd-year student can't follow, rewrite.
- Match awareness level: TOFU readers don't know the problem yet, so start with the problem; BOFU readers know us, so start with the news.

## Reference post (his own, public, 2025): match this register
I'm very excited about this one ⚡

Skycore Semiconductors has raised €5M in seed funding, led by Amadeus APEX Technology Fund (APEX Ventures), with participation from Balnord, Mätch VC, and us, First Momentum Ventures, alongside existing investors and angels.

Power is quickly emerging as a critical bottleneck for AI data centers. NVIDIA's new Kyber architecture, for example, will feature racks consuming around 600 kW. In a few years, we'll likely be eclipsing 1 MW per rack (vs. 30 to 120 kW today). In that context, NVIDIA is advocating for a complete overhaul of data center power infrastructure, shifting to 800VDC by 2027. More voltage = even higher power. Delivering all that power straight to GPUs is a fundamental problem because modern power converters aren't built for these power levels. Skycore is!

The team is developing a semiconductor platform for power conversion that can handle extreme power levels with unprecedented efficiency at the smallest possible footprint. I'm thrilled to work with Pere, Dennis, Thomas and Guifré, who have spent almost a decade perfecting this technology. They've got a lot in store, so watch out for them on their way to becoming the default power semiconductor platform for AI data centers!

## Measured voice (voice_analysis.py, corpus: comment-replies.txt, fund2-compute-post-2025.txt, skycore-post-2025.txt, spoken-quotes-techeu-2025.txt)
Targets for drafts, from his own posts:
- ~14.5 words per sentence; "I" 0.49/100 words, "we/us/our" 2.21/100 words
- 2.45 numbers or units per 100 words: he argues with concrete figures
- 1.47 emoji per 100 words (one as an opener marker, one before a call to action)
- 1.96 em-dashes and 0.49 exclamations per 100 words
- Recurring phrases: at pre seed, the future of, future of compute, first momentum ventures, for ai data, ai data centers, semiconductor platform for, companies at pre

## Openers
- **Opens with a casual, self-aware line before the news.** "Better late than never 😄"
- **Leads with his own excitement and puts an emoji at the end of the line.** "I'm very excited about this one ⚡"
- **Starts with an emoji headline, then uses an em dash to turn to the thesis.** "🧠 Fund II is here — and it's time to double down on one of Europe's greatest opportunities"

## How he explains
- **Describes the industry bottleneck before he names the company.** "Power is quickly emerging as a critical bottleneck for AI data centers."
- **Builds a cause-and-effect chain and sums it up in a short formula.** "More voltage = even higher power."
- **States the problem broadly, then gives the company as the answer in two words with an exclamation mark.** "modern power converters aren't built for these power levels. Skycore is!"
- **Puts two big forces side by side to show why the timing is right.** "At the same time, semiconductor manufacturing is reaching the physical limits of Moore's law"
- **Uses short "from X to Y" pairs to show the whole range of what they cover.** "from chip to compiler" / "from lab to launch"

## Numbers and specifics
- **Gives hard units with a now-versus-later comparison in brackets.** "eclipsing 1 MW per rack (vs. 30 to 120 kW today)"
- **Uses NVIDIA's named products and dated plans as outside proof.** "NVIDIA's new Kyber architecture, for example, will feature racks consuming around 600 kW"
- **States fund terms plainly, with no softening.** "We invest €200k–€1M at pre-seed — often before a company even exists"

## How he credits people
- **Names the lead investor and every co-investor, and lists his own fund last with "and us".** "with participation from Balnord, Mätch VC, and us, First Momentum Ventures"
- **Names founders by first name only and credits how long they have worked on the problem.** "Pere, Dennis, Thomas and Guifré, who have spent almost a decade perfecting this technology"
- **Gives the credit for the work to the team, not the fund, and ends by cheering them on.** "watch out for them on their way to becoming the default power semiconductor platform for AI data centers!"

## Closers and calls to action
- **Lists the sectors he invests in as bullets, then ends with a two-word invitation.** "Let's talk."
- **Asks his own question and answers it, with a flag emoji in front.** "🇪🇺 Our goal? To help turn Europe's research excellence into globally relevant compute champions."
- **Signs off with a slogan built around an em dash.** "The future of compute is being built — and we're here for it."

## Words he uses
- **Calls the field "compute" (as a noun) and uses deeptech VC words: day zero, double down, compounds.** "this is one of the few areas where technical edge compounds over time"
- **Frames things as Europe's research becoming European winners.** "where Europe has world-class research ready to be commercialized"

## Words he never uses
- **No startup hype words like "revolutionary", "game-changer" or "disrupt". His superlatives are tied to a property you can measure.** "unprecedented efficiency at the smallest possible footprint"
- **No humble-brag phrases like "humbled" or "honoured". He states his feelings directly.** "I'm thrilled to work with"

## Written vs spoken register
- **Spoken, he is sober and balanced, and qualifies a point with "That said".** "That said, grants are often essential to accelerate progress"
- **Spoken, he adds short asides in brackets.** "grants are delayed or applications are not accepted (for whatever reason)"
- **Spoken, he is frank about the market, with none of the written cheerfulness.** "you have lots of funds that want to do deeptech and few very good startups"
- **Spoken, he gives founders direct advice as a command, with no emojis and no exclamation marks.** "Don't be afraid to raise what you need to reach your milestones."

This is based on two posts and seven quotes, so the two "never uses" bullets are a best guess. Check them again when there is more of his writing to compare. You also have uncommitted changes in `config/voice.md`; I can merge this into it if you want.
