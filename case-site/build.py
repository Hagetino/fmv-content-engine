#!/usr/bin/env python3
"""Builds case-site/index.html: Parts 1 and 3 come from the hub session's content (parts.json),
Part 2 and the 'how we work' / design sections are written here. Re-run after any content change."""
import json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "parts.json").read_text())
GH = "https://github.com/Hagetino/fmv-content-engine"

CSS = """
:root{--bg:#0b0b0c;--surface:#131316;--raise:#18181c;--line:#24242a;--text:#ececee;--muted:#9a9aa1;--accent:#8c9eff;--warn:#e3a35f}
*{box-sizing:border-box}html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 Inter,system-ui,sans-serif}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
strong,b{font-weight:600;color:#fff}
h1,h2,h3{font-family:Newsreader,Georgia,serif;font-weight:400;line-height:1.2;margin:0}
nav.top{position:sticky;top:0;z-index:10;background:rgba(11,11,12,.82);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
nav.top .in{max-width:1080px;margin:0 auto;padding:12px 24px;display:flex;gap:22px;align-items:center;font-size:14px;overflow-x:auto;white-space:nowrap}
nav.top .brand{color:var(--text);font-weight:600;margin-right:auto}
nav.top a{color:var(--muted)}nav.top a:hover{color:var(--text);text-decoration:none}
nav.top .gh{color:var(--text);border:1px solid var(--line);padding:5px 12px;border-radius:8px}
main{max-width:760px;margin:0 auto;padding:0 24px 120px}
.hero{padding:96px 0 24px}
.hero h1{font-size:clamp(38px,6.4vw,60px);max-width:14ch}
.lede{color:var(--muted);font-size:19px;margin:22px 0 0;max-width:600px}
.meta{color:var(--muted);font-size:14px;margin-top:26px}
.split{display:grid;grid-template-columns:90fr 45fr 45fr;gap:4px;margin:44px 0 10px}
.split a{display:block;background:var(--surface);border-radius:12px;padding:16px 16px 14px;color:var(--text);transition:background .2s}
.split a:hover{background:var(--raise);text-decoration:none}
.split b{display:block;font-family:Newsreader,Georgia,serif;font-weight:400;font-size:19px;margin-bottom:4px}
.split span{color:var(--muted);font-size:13.5px;line-height:1.45;display:block}
.split i{display:block;font-style:normal;color:var(--accent);font-size:13px;margin-bottom:8px}
.splitnote{color:var(--muted);font-size:13px;margin:0}
section{padding-top:110px;scroll-margin-top:40px}
section>h2{font-size:clamp(30px,4.4vw,40px);margin-bottom:8px}
.sub{color:var(--muted);margin:0 0 28px}
.prose h2{font-size:24px;margin:44px 0 12px}
.prose h3{font-size:20px;margin:32px 0 8px}
.prose p{margin:0 0 16px}.prose ul,.prose ol{padding-left:22px;margin:0 0 16px}.prose li{margin-bottom:8px}
.prose li::marker{color:var(--muted)}
.prose blockquote{margin:18px 0;padding:16px 20px;background:var(--surface);border-radius:12px}
.prose blockquote p{margin:6px 0}
.prose code,code{font:13.5px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--text);background:var(--surface);padding:1px 6px;border-radius:5px}
.prose pre{background:var(--surface);border-radius:12px;padding:16px 18px;overflow-x:auto;font-size:12.5px}
.prose pre code{background:none;padding:0}
table{width:100%;border-collapse:collapse;margin:18px 0;font-size:15px}
th,td{text-align:left;padding:10px 12px 10px 0;vertical-align:top}
th{color:var(--muted);font-weight:500}
tr+tr td,tbody tr td{border-top:1px solid var(--line)}
td{font-variant-numeric:tabular-nums}
.why{color:var(--muted)}.why strong{color:var(--text)}
.note{color:var(--muted);font-size:14.5px}
.shortlist{display:flex;flex-direction:column;gap:6px;margin:20px 0 12px}
.cand{background:var(--surface);border-radius:12px}
.cand summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:30px minmax(0,1fr) 130px 120px;gap:12px;align-items:center;padding:14px 16px}
.cand summary::-webkit-details-marker{display:none}
.cand[open]{background:var(--raise)}
.rk{color:var(--muted);font-size:13px;font-variant-numeric:tabular-nums}
.who b{display:block;font-weight:600}.who .role{display:block;font-size:13px;color:var(--muted);line-height:1.4}
.loc{font-size:13px;color:var(--muted)}.arch{display:none}
.sc{display:flex;align-items:center;gap:8px}
.num{font-weight:600;font-size:17px;font-variant-numeric:tabular-nums;width:2.2ch}
.meter{flex:1;height:5px;background:var(--line);border-radius:5px;overflow:hidden;position:relative}
.meter i{display:block;height:100%;background:var(--accent)}
.meter::after{content:"";position:absolute;left:70%;top:-2px;bottom:-2px;width:1px;background:#fff;opacity:.45}
.cand.below .meter i{background:var(--warn)}.cand.below .num{color:var(--warn)}
.cand dl{margin:0;padding:0 16px 6px 58px;display:grid;grid-template-columns:110px minmax(0,1fr);gap:6px 14px;font-size:14.5px}
.cand dt{color:var(--muted);font-size:13px}.cand dd{margin:0}
.cand .links{padding:6px 16px 16px 58px;margin:0;font-size:14px}
@media(max-width:640px){.cand summary{grid-template-columns:24px minmax(0,1fr) 84px}.loc{display:none}.cand dl{grid-template-columns:1fr;padding-left:16px}.cand .links{padding-left:16px}.split{grid-template-columns:1fr}}
.card{background:var(--surface);border-radius:14px;padding:22px 24px;margin:16px 0}
.card h3{font-size:20px;margin-bottom:6px}
.pillars{display:grid;gap:10px;margin:20px 0}
.pillars .card{margin:0}.pillars .share{color:var(--accent);font-size:13.5px;margin-bottom:8px}
.pillars p{margin:0 0 6px}.pillars .aud{color:var(--muted);font-size:14.5px;margin:0}
.claim{font-family:Newsreader,Georgia,serif;font-size:27px;line-height:1.35;color:#fff;margin:10px 0 18px}
.flow{display:grid;gap:20px;margin:24px 0 8px}
.row{display:flex;flex-wrap:wrap;align-items:center;gap:8px 6px}
.row .lbl{width:100%;color:var(--muted);font-size:13.5px}
.step{background:var(--surface);border-radius:10px;padding:8px 13px;font-size:14.5px}
.step.h{box-shadow:inset 0 0 0 1px var(--accent)}
.ar{color:var(--muted);font-size:14px}
.back{width:100%;color:var(--muted);font-size:14px}.back b{color:var(--accent);font-weight:500}
.post{background:var(--surface);border-radius:14px;padding:26px 28px;margin:20px 0 14px;line-height:1.7}
.post p{margin:0 0 13px}.post .who2{display:flex;gap:12px;align-items:center;margin-bottom:16px}
.av{width:40px;height:40px;border-radius:50%;background:#26262b;display:grid;place-items:center;color:var(--muted);font-size:14px}
.post .n{font-weight:600;font-size:15px}.post .r{color:var(--muted);font-size:13px}
video{width:100%;border-radius:14px;background:#000;display:block}
.vid45{max-width:400px}
figure{margin:24px 0}figcaption{color:var(--muted);font-size:14px;margin-top:10px}
.btn{display:inline-block;background:#fff;color:#0b0b0c;font-weight:600;padding:11px 18px;border-radius:10px;font-size:15px}
.btn:hover{text-decoration:none;opacity:.9}
.btn.ghost{background:none;color:var(--text);box-shadow:inset 0 0 0 1px var(--line)}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin:20px 0}
.repo{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:18px 0}
.repo a{display:block;background:var(--surface);border-radius:12px;padding:14px 16px;color:var(--text)}
.repo a:hover{background:var(--raise);text-decoration:none}
.repo code{background:none;padding:0;color:var(--accent)}
.repo span{display:block;color:var(--muted);font-size:13.5px;margin-top:4px}
@media(max-width:640px){.repo{grid-template-columns:1fr}}
.scores{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:16px 0}
.scores div{background:var(--surface);border-radius:12px;padding:16px}
.scores .k{color:var(--muted);font-size:13px}.scores .v{font-size:24px;font-variant-numeric:tabular-nums;margin:4px 0}
.scores p{margin:0;color:var(--muted);font-size:13.5px}
@media(max-width:640px){.scores{grid-template-columns:1fr}}
footer{margin-top:110px;padding-top:20px;border-top:1px solid var(--line);color:var(--muted);font-size:14px}
"""

def cands():
    return "\n".join(P["cands"])

GAP = (HERE / "gap_section.html").read_text()
FUNNEL = (HERE / "funnel_section.html").read_text()
TALENT = (HERE / "talent_section.html").read_text()
PART2 = f"""
<section id="branding">
<h2>Growth: personal branding</h2>
<p class="sub">Dr. Maximilian Ochs · strategy, a working engine and a voice measured from his own writing · <a href="branding.html">Full deep dive</a></p>
<div class="prose">
<h2>Why Max</h2>
<p class="note"><strong>Sorry for calling him Max.</strong> "Deep Tech Max" is simply the better brand, and it's the profile I'm building for him. His own LinkedIn already goes by max-ochs.</p>

<p>Max has the sharpest niche on the team: semiconductors and compute, aerospace and techbio, backed by a physics PhD. He co-led First Momentum's first in-house company creation, and his Deep Tech Hardware Napkin got 653 reactions, the best FMV post we found. Yet he has about 3,500 followers, against roughly 10,000 to 12,000 for the founding partners, and most of his own posts are a year old. With the same expertise and a third of the reach, an hour of work gains the most here.</p>

</div>
{GAP}
<div class="prose">
<h2>Positioning</h2>
<p class="claim">The physicist who finds the bottleneck before the market does, and the European founders solving it.</p>
<p class="why"><strong>Why:</strong> in the startup ecosystem, VCs stand out by how useful they are to founders before there is a deal. Physics is Max's lens, but startups and the people building them are always the subject. Every post names a startup, founder, round, programme or ecosystem player.</p>
</div>
<div class="pillars">
<div class="card"><h3>Bottlenecks, and who is building around them</h3><div class="share">Discovery · 40%</div><p>Physics-first explainers (power for AI data centres, chip inspection, geothermal, space) and the European startups attacking each one. Includes a monthly market map, "European Deep Tech Rounds of the Month".</p><p class="aud">For founders, would-be founders and engineers. Maps get saved and shared, and they reach founders before they raise.</p></div>
<div class="card"><h3>From lab to pre-seed</h3><div class="share">Trust · 40%</div><p>Napkin benchmarks, talking to FMV before incorporating, public money (SPRIND, EXIST, EIC), first customers, lessons from building a company in-house.</p><p class="aud">For PhDs, spinout teams, tech-transfer offices and accelerators. It's where FMV itself comes from: campus entrepreneurship.</p></div>
<div class="card"><h3>Inside the pre-seed bet</h3><div class="share">Proof · 20%</div><p>Why-we-invested memos, portfolio rounds and jobs, the Fund II thesis "from chip to compiler", credit to co-investors.</p><p class="aud">For co-investors, LPs, talent and founders deciding whom to pitch.</p></div>
</div>
{FUNNEL}
<div class="prose">
<h2>Content strategy</h2>
<ul>
<li><strong>Cadence.</strong> Two LinkedIn posts a week (Tuesday and Thursday mornings, CET), rising to three after eight weeks. One blog piece a month becomes 3 to 4 posts, and one stage a quarter gets cut into clips. <span class="why">That's sustainable for an investor, and consistency beats volume.</span></li>
<li><strong>One thing per post</strong>, with one concrete mechanism or number and a public source for every figure. <span class="why">A wrong number costs an investor more than a missed post.</span></li>
<li><strong>Distribution.</strong> 20 minutes of comments a day on founders' and co-investors' posts, plus about 100 targeted connects a week, warm intros first. <span class="why">Posts only reach his own network, so growing the right network is the lever.</span></li>
<li><strong>Measure founders, not likes.</strong> Founder and researcher comments and DMs, inbound pitches tagged "source: Max content" in Attio, warm intros made.</li>
</ul>
</div>
<div class="prose">
<h3>Connection strategy: automated queue, paced sending</h3>
<p>Every post only reaches Max's own network, so the network is the lever. A bigger, more relevant network means more views, and a profile that founders and co-investors already see in their feed reads as more credible.</p>
<ul>
<li><strong>Find everyone relevant, automatically.</strong> The engine builds the target list from the network database: scientist-founders, CTOs, PhDs and spinout teams in semis and compute, aerospace and techbio, tech-transfer offices, co-investors and ecosystem builders. It scores them, removes anyone already connected, and puts warm paths first.</li>
<li><strong>A personal note for each.</strong> Under 200 characters, in Max's voice, naming something specific (their round, paper or talk). Max approves the week's batch in one go in Slack.</li>
<li><strong>Sent automatically, at a human pace.</strong> A sending tool spreads about 100 requests a week over working hours, inside LinkedIn's weekly invite limit, and logs every accept in Attio. Each new connection gets his next post in their feed.</li>
<li><strong>Guard rails.</strong> Pause at once on any LinkedIn warning, keep the acceptance rate above about 40% by cutting segments that don't accept, and never send automated follow-up messages. Conversations stay human.</li>
</ul>
<p class="why"><strong>The trade-off, openly:</strong> LinkedIn's User Agreement prohibits automated activity, so this carries some risk for Max's account. That's why sending is capped and paced, the target list is narrow rather than "everyone", and Max decides whether to switch it on. The manual fallback is the same queue sent by Max or an assistant in about 10 minutes a day.</p>
</div>
<div class="prose">
<h2>How we captured Max's voice</h2>
<p>I collected everything Max has published in his own name: his Skycore and Fund II posts, his comment replies and his interview quotes in Tech.eu. FMV company posts that quote him were left out, because the comms team writes those. The engine measures this text in plain code, and Claude names his rhetorical moves.</p>
</div>
<table>
<tr><th>Measured</th><th>Max</th><th>Engine draft before</th></tr>
<tr><td>"we / us / our" per 100 words</td><td>2.2</td><td>0.6</td></tr>
<tr><td>"I" per 100 words</td><td>0.5</td><td>1.1</td></tr>
<tr><td>Numbers and units per 100 words</td><td>2.5</td><td>2.3</td></tr>
<tr><td>Em-dashes / emoji per 100 words</td><td>2.0 / 1.5</td><td>0 / 0</td></tr>
</table>
<div class="prose">
<p>His moves: conviction plus one emoji up front ("I'm very excited about this one ⚡"), the bottleneck before the company ("More voltage = even higher power."), hard units with a now-versus-later comparison ("1 MW per rack (vs. 30 to 120 kW today)"), co-investors credited before "and us, First Momentum Ventures", and founders named by first name.</p>
<p class="why"><strong>Why it matters:</strong> Max writes as "we", team-first, while the drafts were drifting towards "I". So the measured voice overrides the AI judge's rules, and Max's own edits override both.</p>
<p class="why"><strong>It gets better with use:</strong> the more Max edits drafts and the more his posts run, the closer the engine gets to his voice and to what founders respond to. Each edit becomes a rule, and the analytics re-weight the pillars every month.</p>

<h2>The engine</h2>
</div>
<div class="flow">
<div class="row"><div class="lbl">Content, every week (Slack is the front door)</div><span class="step">Research startup news</span><span class="ar">→</span><span class="step">Brief with 5 ideas</span><span class="ar">→</span><span class="step h">Max picks 2 and adds an opinion</span><span class="ar">→</span><span class="step">Draft in his voice</span><span class="ar">→</span><span class="step">Two judges, revise, keep the best</span><span class="ar">→</span><span class="step h">Max approves in Slack</span><span class="ar">→</span><span class="step">LinkedIn scheduler</span><div class="back">His edits, judge critiques and monthly analytics <b>→ rules the next run reads first</b></div></div>
<div class="row"><div class="lbl">Network, every week (Attio is the system of record)</div><span class="step">Ecosystem records in Attio</span><span class="ar">→</span><span class="step">Who on the team knows whom (Groovin and LinkedIn exports)</span><span class="ar">→</span><span class="step">Queue of 100, warm intros first</span><span class="ar">→</span><span class="step h">Max approves the batch</span><span class="ar">→</span><span class="step">Sent at a human pace</span><div class="back">Acceptance and conversation rates <b>→ re-weight the next 100 slots</b></div></div>
<div class="row"><div class="lbl">Comments, every day</div><span class="step">Posts worth answering</span><span class="ar">→</span><span class="step">3 options in his voice, or "skip"</span><span class="ar">→</span><span class="step h">Max posts</span></div>
</div>
<p class="note">Highlighted steps are human. Nothing posts or comments on its own. Connection requests are the one automated step: capped, paced and approved by Max each week. Max spends about 30 minutes a week, plus his daily comments. Full automation of comments is possible but deliberately off: LinkedIn's User Agreement bans automated activity, and one off-tone comment on a founder's round costs more trust than a hundred good ones earn.</p>
<div class="prose">
<p>The network design copies the master contact database I run at i5growth: one deduplicated list, a per-teammate "LinkedIn Network" tag built from each person's LinkedIn export, campaigns per teammate, and checks that stop duplicates before import. At FMV it turns cold outreach into warm intros, stops two partners messaging the same founder, and makes the network an asset of the firm.</p>
<p>The improvement loop ran three times on 6 December. The best drafts scored 7.1 to 7.3 out of 10. First drafts didn't improve yet (6.95 → 6.50 → 6.39): three posts per run is noise, and run 3 used a stricter judge. The next step is a fixed set of 10 test ideas and a frozen judge. <a href="branding.html#the-engine">Details and the unedited outputs</a>.</p>

<h2>Round announcements, amplified on purpose</h2>
<p>Funding rounds don't go viral by chance. The companies that get millions of views line up their supporters first. There should be a real launch strategy for every round, company launch and product launch, scheduled ahead of time. FMV can run it as a launch kit:</p>
<ul>
<li><strong>Plan it like a launch, weeks ahead.</strong> Every round, company launch or product launch gets a launch plan 3 to 4 weeks out: the date (no clash with other portfolio news), the film and post texts, and the press embargo. <span class="why">The first hours decide how far a post travels, and they can't be organised on the morning itself.</span></li>
<li><strong>Calendar invites for everyone involved.</strong> Founders, FMV partners, co-investors and selected portfolio founders get a calendar invite for the launch slot, with their own draft post, the link to repost and a time window. Partners and co-investors post their own take, portfolio founders quote-post, and the wider network reposts. <span class="why">Coordinated, not copy-paste: each person posts in their own words, at the same time.</span></li>
<li><strong>A launch week, not a launch post.</strong> Day 1 the founder announces and everyone engages in the first hour. Over the following days, Max's "why we invested", co-investor posts, a team or hiring post and the press pick-up keep it in the feed. <span class="why">For that week the whole ecosystem talks about the company, because everyone sees it from several people they follow.</span></li>
<li><strong>Rule:</strong> only real people who were asked. No paid pods, no bots.</li>
</ul>
</div>
<figure><video class="vid45" src="media/starforge-film.mp4" controls playsinline preload="metadata"></video><figcaption>Concept film for Starforge's €6.6M pre-seed, co-led by FMV. Made in code with ElevenLabs voice and music for this case. Not Starforge's official material.</figcaption></figure>

<div class="prose"><h2>Sample draft in Max's voice</h2></div>
<div class="post"><div class="who2"><div class="av">MO</div><div><div class="n">Dr. Maximilian Ochs</div><div class="r">Pillar 2 · from lab to pre-seed</div></div></div>
<p>Only 26% of deep-tech pre-seed teams had a business co-founder.</p><p>A year earlier, it was 54%.</p>
<p>That's one of the numbers from our Deep Tech Hardware Napkin — built from 100+ funding rounds across 20+ European VCs. For a long time, the advice to scientist-founders was simple: find an MBA, make them CEO, go back to the lab.</p>
<p>Investors are moving away from that. At pre-seed, the biggest risk is the physics. The person who understands it best is also the one who can tell a customer what the system will do in three years, and what it won't.</p>
<p>What we look for instead: technical founders with commercial intuition. You don't need a sales title for that. You need to know who signs the purchase order, and which number on your spec sheet they actually pay for.</p>
<p>So if you're a PhD sitting on a breakthrough, waiting for "the business person" to show up: don't wait. Make the first calls yourself.</p>
<p style="margin:0">Full Napkin data in the comments 👇</p></div>
<p class="why"><strong>Why this post:</strong> it makes one point, rests on FMV's own public data, and speaks straight to scientist-founders. Both figures come from FMV's public Napkin 2025 post.</p>
<div class="btns"><a class="btn" href="branding.html">Read the full Part 2 deep dive</a><a class="btn ghost" href="{GH}">The engine on GitHub</a></div>
</section>
"""

HOW = f"""
<section id="how">
<h2>How we work</h2>
<p class="sub">One person, a team of AI agents, and a rule that a human makes every judgement call and sends every message</p>
<div class="prose">
<p>I ran this case the way I'd run the platform job: as a small system of agents with clear owners, shared files and a review step before anything reaches a founder.</p>
</div>
<table>
<tr><th>Agent</th><th>Owned</th><th>Output</th></tr>
<tr><td>Hub session (Claude Code, MacBook)</td><td>Parts 1 and 3, the grading loop</td><td>Shortlist of 10, scoring rubric</td></tr>
<tr><td>Research subagents (in parallel)</td><td>Benchmarks, German and international lanes, institutes, patents</td><td>Candidate evidence with sources</td></tr>
<tr><td>Content-engine session (Claude Code, Mac mini)</td><td>Part 2: voice analysis, engine, network and comment tools, this site</td><td><a href="{GH}">GitHub repo</a>, deep dive</td></tr>
<tr><td>Film session (Claude Code + ElevenLabs + Veo)</td><td>Starforge round film, talent-pool video</td><td>The two films on this page</td></tr>
<tr><td>Codex (earlier, at i5growth)</td><td>The master contact database this network design is based on</td><td>Dedup, network tags, pre-import checks</td></tr>
</table>
<div class="prose">
<ul>
<li><strong>Coordination:</strong> sessions share one alignment file and message each other directly. When two of them disagreed, for example on Part 2's positioning and cadence, the alignment file decided and both sides took the better half.</li>
<li><strong>Grading loop:</strong> I wrote a rubric from your side of the table (brief compliance, insight, evidence, practicality, writing, confidentiality). A fresh agent graded each part, I fixed what it found, and it graded again.</li>
<li><strong>Human in the loop:</strong> agents research and draft. I chose the role, the person, the positioning and every edit. Nobody named here was contacted, and LinkedIn was used view-only from my own account.</li>
</ul>
</div>
<div class="scores">
<div><div class="k">Part 1</div><div class="v">40 → 48 <small class="note">/ 60</small></div><p>Character counts fixed, below-the-bar picks explained, owners named for warm asks</p></div>
<div><div class="k">Part 2</div><div class="v">40 → 49 <small class="note">/ 60</small></div><p>Unsourced claims removed, triggers, owners and Max's time added</p></div>
<div><div class="k">Part 3</div><div class="v">36 → 44 <small class="note">/ 60</small></div><p>Rewritten around four loops, then graded by a stricter reviewer: consent before names, privacy rules tested in code, assumptions marked</p></div>
</div>

<div class="prose"><h2>See the work on GitHub</h2>
<p>This page tells you what I did. The two repositories show what I built: the actual code, prompts and outputs, so you can check how every part was made and run it yourself.</p></div>
<div class="repo">
<a href="{GH}"><code>fmv-content-engine</code><span>Part 2 engine: voice analysis, drafts, the improvement loop, the network database, comment assist, and this website</span></a>
<a href="https://github.com/Hagetino/fmv-case-films"><code>fmv-case-films</code><span>How the Starforge and talent-pool films and their inspiration boards were made</span></a>
<a href="{GH}/blob/main/voice_analysis.py"><code>voice_analysis.py</code><span>Measures Max's style and checks every draft against it</span></a>
<a href="{GH}/blob/main/loop.py"><code>loop.py</code><span>Two judges, revisions, lessons for the next run</span></a>
<a href="{GH}/blob/main/network.py"><code>network.py</code><span>Ecosystem database, who knows whom, weekly queue</span></a>
<a href="{GH}/tree/main/examples"><code>examples/</code><span>Real outputs from the 6 December runs</span></a>
</div>

<div class="prose"><h2>How the films and boards are made</h2>
<p>I start from my self-built <strong>taste graph</strong>: references I've rated against each other (launch films, product sites, motion), which set the look before anything is generated. I use it for design work like this case, too. From there:</p></div>
<div class="shots">
<figure><img src="media/process/board.jpg" alt="Inspiration board for the Starforge film" loading="lazy"><figcaption><b>1. Inspiration board.</b> Brand colours and fonts, a timed shot plan, reference rows per shot, my taste-graph refs and the prompts.</figcaption></figure>
<figure><img src="media/process/stills.jpg" alt="Generated still frames" loading="lazy"><figcaption><b>2. Stills, then motion.</b> Each shot starts as a generated still. The video model only animates a chosen start frame, which keeps it from looking AI-made.</figcaption></figure>
<figure><img src="media/process/frame.jpg" alt="Frame of the Starforge film rendered from code" loading="lazy"><figcaption><b>3. Film in code.</b> Every frame is a function of time in an HTML page, rendered frame by frame in headless Chrome, with ElevenLabs voice and music.</figcaption></figure>
</div>
<p class="note">Full steps, prompts and render scripts: <a href="https://github.com/Hagetino/fmv-case-films">github.com/Hagetino/fmv-case-films</a>. The method is also packaged as a reusable skill, <a href="https://github.com/Hagetino/launch-video">launch-video</a>.</p>

</section>
"""

TICK = "".join(f"<span>{t}</span>" for t in ["hiring","telura","personal branding","dr. maximilian ochs","talent pool","how we work","github"])
PAGE = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>First Momentum · Platform Associate case · Lukas Hager</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="styles.css"><script defer src="/_vercel/insights/script.js"></script></head>
<body>
<div class="ticker"><div class="in">{TICK}{TICK}</div></div>
<nav class="top"><div class="in"><a class="brand" href="#top">Lukas Hager<br><span class="tone" style="font-weight:400">case study for first momentum</span></a><a href="#hiring">Hiring</a><a href="#branding">Branding</a><a href="#talent">Talent pool</a><a href="#how">How we work</a><a class="gh" href="{GH}">GitHub</a></div></nav>
<main id="top">
<header class="hero">
<div class="box"><p class="hey" style="grid-column:1/-1;margin:0 0 -8px;font-family:var(--display);text-transform:uppercase;font-size:14px;color:var(--purple)">Hey hey, sorry for stealing your website design ■</p><h1>Hiring, brand and talent pool, as one system</h1>
<div class="side"><p style="margin-top:0"><span class="tone">three tasks, one idea:</span> start from what founders already like, let their ratings flow back, and keep a human on every message that goes out.</p><p class="tone" style="margin-bottom:0">Lukas Hager · Platform Associate case · 6 Dec 2026</p></div></div>
</header>
<div class="split" style="margin-top:28px">
<a href="#hiring"><i>90 min</i><b>Candidate sourcing</b><span>Telura, Head of Drilling Systems. 10 profiles found by working outward from the founder's benchmarks, warm intros first.</span></a>
<a href="#branding"><i>45 min</i><b>Personal branding</b><span>Dr. Maximilian Ochs, with a working engine and a measured voice.</span></a>
<a href="#talent"><i>45 min</i><b>Talent pool</b><span>A pocket CRM for the team, four loops, a founder update that learns.</span></a>
</div>
<p class="splitnote">Widths follow the suggested 90 + 45 + 45 minute split.</p>
<div class="card" style="margin-top:28px"><h3>Built to get better with use</h3>
<p style="margin:0">Most of this starts as a good first version and improves every time it runs. In hiring, the founder rates each profile 1 to 3, and those ratings re-weight the score for the next batch. On LinkedIn, every edit Max makes to a draft becomes a rule the engine reads first next time, and monthly analytics shift the topic mix towards what founders actually respond to. In the talent pool, founder ratings decide who gets surfaced again. The first week is the worst it will ever be.</p></div>

<section id="hiring">
<h2>Hiring: candidate sourcing</h2>
<p class="sub">Role B · Telura · Munich</p>
<div class="card" style="margin:0 0 36px"><h3>A note before the list</h3>
<p>From my experience, deep-tech talent is very hard to find on LinkedIn, and not much easier through other external sources. The people who can build a drilling system rarely keep an up-to-date profile, and they don't answer cold InMails. In practice I'd expect most of these hires to come through close networks: the team's and portfolio founders' contacts, labs and institutes, conferences, and warm intros. The systems in the later parts of this case are built for exactly that. The network database in Part 2 shows who on the team knows whom, and the talent pool in Part 3 keeps track of who is open to a move.</p>
<p style="margin:0">This challenge forced me to start cold, so below is how I'd source without a network, from several parts of the internet, not just LinkedIn or Sales Navigator. LinkedIn was one wide source among several. Next to filtered LinkedIn searches I worked outward from what the founder's benchmarks actually built: patents and their co-inventors, technical papers (SPE), company teams and product histories, research institutes and conference speakers. The strongest hits came from the benchmarks' patents and teams, not from LinkedIn headlines.</p></div>
<div class="prose">{P['hiring']}</div>
<div class="prose"><h2>The 10 profiles for the founder</h2><p class="note">Score 0 to 100, bar at 70. Click a row for details.</p></div>
<div class="shortlist">{cands()}</div>
<p class="note">{P['legend']}</p>
</section>
{PART2}
<section id="talent">
<h2>AI tools and workflows: talent pool</h2>
<p class="sub">A pocket CRM for every team member, and four loops that keep the network current, searchable and useful to founders</p>
<figure><video src="media/talent-pool.mp4" controls playsinline preload="metadata"></video><figcaption>62-second walkthrough of the pocket CRM and the four loops, made in code for this case with demo data. <a href="media/talent-loops.html" target="_blank" rel="noopener">Watch it as a live HTML animation</a>.</figcaption></figure>
{TALENT}
</section>
{HOW}
<footer>Prepared for First Momentum Ventures as part of a confidential case study. Public information only; no one named here was contacted. · <a href="{GH}">GitHub</a> · <a href="branding.html">Part 2 deep dive</a></footer>
</main></body></html>
"""

PAGE = re.sub(r'<h2>(.*?)</h2>\n<p class="sub">(.*?)</p>', r'<div class="sechead"><h2>\1</h2><p>\2</p></div>', PAGE)
PAGE = re.sub(r'(<section id="[a-z]+">)', r'\1<div class="wrap">', PAGE).replace("</section>", "</div></section>")
(HERE / "index.html").write_text(PAGE)
print("built", len(PAGE))
