# Pre-Seed Fundraising Guide: Indian Defense / Dual-Use Drone + Counter-UAS Startup

Built from the **`vc-fundraising` Claude Code plugin** ([tjboudreaux/cc-skills-vc-fundraising](https://github.com/tjboudreaux/cc-skills-vc-fundraising), commit `dc227c8`) and adapted for:

- **Stage:** Pre-seed (prototype, no paying customers yet)
- **Segment:** Defense / dual-use drones + counter-UAS (C-UAS) / software
- **Market:** India

> **Scope:** This guide covers fundraising strategy, process, and the public policy and funding landscape (research current to Dec 2026).
> Product and technical content is deliberately left for you to write. Everything in `[brackets]` is a placeholder for your real data.
> The plugin's hardest rule applies throughout: **never invent traction, interest, or term sheets.** VCs talk to each other.

---

## 1. What the plugin is (and how to run it yourself)

The plugin is a set of fundraising prompts and frameworks drawn from Sequoia, a16z, Benchmark, Floodgate, NFX and YC.

| Command | What it does |
|---|---|
| `/build-narrative` | Discovery interview, then a Sequoia-format narrative and 10-slide deck |
| `/pitch-review` | Scores a pitch on 11 dimensions (out of 55), with rewrites |
| `/qa-prep` | Lists the 10 toughest likely VC questions and coaches answers (Acknowledge-Bridge-Message) |
| `/fundraise-plan` | Readiness scorecard (13 proof points), week-by-week plan, target-list strategy |
| `/investor-update` | Monthly update in the "5-15" format (5 min to read, 15 min to write) |
| `/board-deck` | Board meeting structure (for after you have a board) |

It also has **5 agents** (pitch-analyst, narrative-architect, qa-coach, fundraise-strategist, investor-update-writer) and **2 auto-activating skills** (fundraising-narrative, investor-relations).

**To use it interactively on your machine** (per the repo README):

```bash
git clone https://github.com/tjboudreaux/cc-skills-vc-fundraising.git
claude plugin add /path/to/cc-skills-vc-fundraising
```

Then start with `/build-narrative`. The copy cloned in this cloud session is temporary.

**Caveat:** The plugin is US-centric (Sequoia decks, US VC norms). Below, its frameworks are adapted to Indian pre-seed defense realities: smaller checks, heavy reliance on government grants, and long trial-to-order cycles.

---

## 2. What pre-seed investors will judge you on

The plugin's stage table says the pre-seed question is **"Is this worth exploring?"** The evidence that answers it:

| Evidence | What "good" looks like at pre-seed | Your answer |
|---|---|---|
| **Earned secret** | One sentence that most people would disagree with, learned through your own direct experience, not from a report. | `[ ]` |
| **Why now** | A dated, verifiable change: "In [date], [change], making [solution] necessary for the first time." | `[ ]` |
| **Founder-market fit** | Why your team specifically: domain years, prior builds, access to end users. | `[ ]` |
| **Prototype** | What exists and has been demonstrated, and who saw it. | `[ ]` |

**Mike Maples' three-slide test:** if (1) what you do, (2) your non-obvious insight, and (3) proof of the insight don't work as three slides alone, a longer deck won't save the pitch.

**Revenue growth is not expected at pre-seed.** The plugin's "10%+ month-over-month for 6+ months" bar is for Series A. Don't contort your story to imitate it.

---

## 3. "Why now": dated, public inflections you can cite

Pick the **1–2** that most directly create demand for *your* product. Then use the plugin's second-order lens: what does each change cause next (for buyers, competitors, suppliers)?

| Date | What changed | Why it matters for fundraising |
|---|---|---|
| **15 Aug 2025** | PM announced **Mission Sudarshan Chakra**, a national air-defence shield to be fully operational by **2035**, covering military and civilian sites. Medium-term plan 2025–30, long-term 2030–35. | A decade-long, top-down national program. It answers "is this a short-term spike?" |
| **Oct 2025 – Jan 2026** | Counter-drone procurement moved: the Army's **SAKSHAM** C-UAS grid went through Fast Track Procurement (Oct 2025), and **Indrajaal** (Grene Robotics) secured **₹100 crore** in MoD contracts (Jan 2026). | Shows that buyers are actually issuing orders, not just strategy documents. |
| **1 Feb 2026** | Union Budget FY27: MoD gets **₹7.85 lakh crore** (+15.19%). Capital outlay is **₹2.19 lakh crore** (+21.84%). Of ₹1,85,467 crore in capital acquisition, **₹1,39,100 crore (~75%) is earmarked for domestic industry**. | The domestic earmark is the core structural tailwind for an Indian startup. |
| **2023 → 2026** | Chinese-origin components were barred from military drones (2023), and reports in 2026 describe a stricter verification framework. The Drone Federation of India flagged **689 GeM tenders** (Mar 2021–Nov 2026) that still specified Chinese drones or components. | Supply-chain provenance becomes a selling point. A clean, traceable bill of materials is a differentiator. |
| **2 Apr 2026** | Record defence exports of **₹38,424 crore** in FY26 (+62.66%), with **₹17,353 crore** from the private sector. Target: **₹50,000 crore by FY2029–30**. | Supports a venture-scale story that goes beyond a single domestic buyer. |
| **2025–26 (draft)** | Draft **DAP 2026** adds iDEX/TDF chapters, minimum pilot orders after trials, and a 5-year assured-order framework. | If finalised, it shortens the "valley of death". **Check the final text before citing.** |
| **Jul 2025 (reported)** | Reuters reported a planned **₹2,000 crore** drone incentive scheme over 3 years (drones, components, software, counter-drone), targeting 40% localisation of key components by FY2027–28. | Potential non-dilutive upside. **Launch not confirmed; verify.** |

**Authenticity check (from the plugin):** Urgency must be real. Security-driven demand gets questioned as a spike, so pair any event with structural evidence: the 2035 program timeline, multi-year budget growth, and the domestic earmark.

---

## 4. Market sizing: the method, with public anchors

The plugin's rule is **bottom-up first** (it proves you know your customer), **then top-down** (it shows ambition). Avoid the "1% of a huge number" fallacy.

### Bottom-up (fill this in from your own customer discovery)

```
SAM = [number of buying units or sites you can name]
      × [units or licences each buys per year]
      × [your realistic price]

SOM = the share of SAM you can win in 3–5 years,
      given trial and procurement cycle times
```

Where the inputs come from: published RFIs and tenders (MoD, GeM), iDEX problem statements, and your own conversations with end users and procurement officers. **Cite each input's source on the slide.**

### Top-down anchors (public numbers)

| Anchor | Figure | Note |
|---|---|---|
| India capital acquisition for domestic industry (FY27) | ₹1,39,100 crore | Each **1% = ~₹1,391 crore/yr** (plain arithmetic, not a forecast) |
| Global counter-UAS market | **$9.17B (2026) → $29.70B (2031)**, 26.5% CAGR | Vendor estimate (MarketsandMarkets). The earlier edition said $6.64B (2025) → $20.31B (2030). |
| India drone market | $0.47B (2025) → $1.39B (2030) (MarketsandMarkets). Other firms differ widely, e.g. EY-FICCI's 2022 estimate of ~₹2.5 trillion by 2030. | The spread is so wide that **your bottom-up numbers matter more** than any vendor figure. |
| Indian defence exports | ₹38,424 crore (FY26) → ₹50,000 crore target (FY30) | Supports an export expansion slide |

**Venture-scale path (plugin principle 6: show how you expand the market):** domestic defence → homeland security and critical infrastructure (Sudarshan Chakra includes civilian sites) → exports → dual-use civil markets. Show the order you'll enter them in and what unlocks each step.

---

## 5. The 10-slide deck (Sequoia format)

Run **the Heading Test**: the 10 headlines read alone should tell the whole story. Put **numbers in place of adjectives** in every claim.

| # | Slide | Headline pattern | What goes on it |
|---|---|---|---|
| 1 | **Company purpose + investment thesis** | "We [verb] [what] for [whom]." | One sentence, then 3–8 thesis bullets (template below) |
| 2 | **Problem** | "[User] loses [quantified pain] because [status quo]." | Told from the user's side, with one real (non-sensitive) story |
| 3 | **Solution** | "[User] goes from [before] to [after]." | The user's transformation, not a feature list. **The customer is the hero; you are the mentor.** |
| 4 | **Why now** | "Before [date], this wasn't possible/needed. Now…" | 1–2 inflections from Section 3, with sources |
| 5 | **Market** | "[₹X] crore we can name, inside a [₹Y] crore budget line" | Bottom-up first, then top-down |
| 6 | **Competition** | "Why [user] picks us over [alternative]" | Honest landscape: public-sector units, large private groups, other startups, imports. **Never claim "no competition."** |
| 7 | **Product** | "What it does today" | Demo video and what's built vs. on the roadmap. Keep sensitive technical details out of the deck. |
| 8 | **Business model** | "How we get paid" | Procurement path (grant → trial → order), pricing approach, and recurring revenue (support, software, training) |
| 9 | **Team** | "Why us" | Founder-market fit, advisors, domain experience (not CVs) |
| 10 | **The ask** | "₹[X] crore to reach [milestone] by [date]" | Use of funds mapped to milestones, the non-dilutive funding track, and your runway |

### Slide 1 investment-thesis template (3–8 bullets)

- **Market:** India earmarked ~75% of FY27 defence capital acquisition (₹1,39,100 crore) for domestic industry, and `[your segment]` is `[evidence of buying activity]`.
- **Insight:** `[your earned secret, in one sentence]`
- **Team:** `[founder-market fit in one line]`
- **Proof:** `[prototype milestone]`, `[user validation, e.g. letters of interest or a grant shortlist]`
- **Path:** `[grant] → [trial] → [first order]`, then `[export / adjacent market]`
- **Ask:** ₹`[X]` crore for `[N]` months to reach `[milestones]`

### The 30-second retell (write it the way a VC partner would)

> "[Company] does [what] for [who]. Their insight is [earned secret]. They've [proof point], and demand is being driven by [inflection]. The founders [credibility]. They're raising ₹[X] crore to [milestone]. I think we should look because [why it could return the fund]."

If you can't fill this in cleanly, the deck isn't ready.

---

## 6. Readiness scorecard: the plugin's 13 proof points, adapted to pre-seed

The plugin says to score each 1–5, and to launch only with 4+ on at least 8. **If you score below 3 on narrative or validation, fix that first.**

| Proof point | Pre-seed bar (adapted) | Score |
|---|---|---|
| Traction | User validation: letters of interest, grant or challenge shortlisting, trial invitations | `[ ]` |
| Product-market fit | A specific, *desperate* user group with a written problem statement | `[ ]` |
| Unit economics | A credible cost and price path; you know your bill-of-materials cost | `[ ]` |
| Big vision | A domestic → homeland security → export → dual-use path | `[ ]` |
| Narrative | Problem, why now and solution connect, and the 30-second retell works | `[ ]` |
| Team | Domain credibility, and the ability to hire engineers | `[ ]` |
| Defensibility | Something that compounds: data, integration, certifications, relationships | `[ ]` |
| Supply-chain compliance (added for India defence) | A traceable bill of materials with no restricted-origin components, and a documented supplier plan | `[ ]` |
| Scarcity potential | Can you run a compressed 2–3 week process? | `[ ]` |
| VC relationships | Warm paths to at least 10 target investors | `[ ]` |
| Momentum | Recent milestones you can date | `[ ]` |
| Deck quality | Passes the Heading Test, with numbers instead of adjectives | `[ ]` |
| Social proof | Respected advisors, angels, or a grant win | `[ ]` |

---

## 7. Ten tough questions to prepare (business-level)

The plugin's **Acknowledge → Bridge → Message** method: never dodge; acknowledge the concern, bridge to evidence, deliver your point with a number.

| # | Question | Why they ask | The trap | Your ABM scaffold |
|---|---|---|---|---|
| 1 | "Defence procurement takes years. How do you survive until the first order?" | Fear that you run out of money mid-trial | "The government is moving fast now" | A: "Cycles are long." B: "So we fund development non-dilutively through `[iDEX/ADITI/TDF]` and target `[fast-track route]`." M: "This round covers `[N]` months, to `[milestone]`." |
| 2 | "Why won't BEL, the big private groups, or the PSUs just do this?" | Incumbent risk | Disparaging incumbents | A: "They will compete in parts of it." B: "Our edge is `[speed/focus/insight]`." M: "We can also sell to them as a subsystem partner: `[evidence]`." |
| 3 | "You named two segments. Which one is the company?" | Focus risk | "Both, equally" | Lead with one wedge. Show the other as the expansion that reuses `[shared team/tech/customer]`. |
| 4 | "Isn't this demand a short-term, conflict-driven spike?" | Durability | Relying only on recent events | Cite structural evidence: Sudarshan Chakra to 2035, FY27 capital +21.84%, the ~75% domestic earmark. |
| 5 | "Can you prove where your components come from?" | Compliance exposure | "We're mostly indigenous" | Show `[X]%` domestic content by value, a supplier list, and a plan for the remaining items. |
| 6 | "How does this become a ₹1,000 crore+ company?" | Power-law math | A top-down-only answer | Walk the expansion path: domestic → homeland security → exports (₹50,000 crore national target) → dual-use. |
| 7 | "Why is your team the one to do this?" | Founder-market fit | Listing CVs | The story of how you *earned* the insight, plus your access to users. |
| 8 | "Why this amount, and why now?" | Capital efficiency | A round number with no plan behind it | Map each ₹ crore to a dated milestone. Show the grant leverage on top of equity. |
| 9 | "How will you handle export controls?" | Hidden time-to-revenue | Promising export revenue in year 1 | Exports come later and require SCOMET/MoD authorisation. Show it as phase 3, not year 1. |
| 10 | "Who else are you talking to?" | Competitive dynamics | Inventing interest | Give an honest status: "We're in conversations with `[n]` funds and plan to decide by `[date]`." |

**Pre-mortem (from the plugin):** imagine a VC passes and tells a partner, "Good team, but Q&A killed it because ___." Your likeliest blank is **#1 or #5**, so rehearse those two the most.

---

## 8. Fundraise plan: Dec 2026 → Apr 2027

The plugin's timing rules: best months are **Jan–Mar** (avoid Q4 and August); a seed-stage process takes **2–4 months**; start with **6+ months of runway** and never raise from desperation; **compress Tier 1 meetings** into the same window.

| When | Actions |
|---|---|
| **Now → 31 Dec** | Fill in Section 10's questionnaire. Draft the deck. Build a 30–50 name target list. Map warm intros (aim for 2–3 paths per Tier 1 investor). Prepare the data room: incorporation documents, cap table, financial plan, grant applications, compliance and bill-of-materials documentation. |
| **Jan 2027, weeks 1–3** | Practice pitches with Tier 3 and some Tier 2 investors. Refine the deck after each meeting (the plugin's OODA loop: observe, orient, decide, act). Apply to any open iDEX/ADITI calls. |
| **1 Feb 2027** | **Union Budget FY28.** Update every budget number in your deck the same day. |
| **8–12 Feb 2027** | **Aero India**, AFS Yelahanka, Bengaluru. The defence ecosystem is concentrated there that week, so schedule investor and partner meetings around it. |
| **Mid-Feb → early Mar** | Tier 1 meetings compressed into 1–2 weeks. Send follow-ups the same day. Set a soft decision date. |
| **Mar → Apr** | Partner meetings, then term sheet and close. Announce, then start monthly updates right away. |

**When you get a term sheet** (per the plugin): tell the other active funds that one exists and give your decision date. **Don't share its terms.** Choose partner quality and fund fit over the highest valuation.

---

## 9. Investor landscape (verify fit and partner before any outreach)

### Funding climate

- India defence tech raised a **record $247M in 2025** (Tracxn, Jan 2026 report). Cumulative funding is $711M across 232 rounds, with Bengaluru leading.
- **2026 has been much tighter:** YourStory, citing Tracxn, reports **$73M across 27 deals through Oct 2026**. Tracxn reports vary in scope, so the totals differ, but the direction is clear. Overall Indian tech deal volume fell 38% in Jan–Sep 2026.
- **What that means for you:** expect smaller pre-seed checks. Use grants to extend runway and as third-party validation.

### Recent sector rounds (useful as comparables)

| Company | Round | Lead / investors | When |
|---|---|---|---|
| Unmannd | $2M pre-seed | Speciale Invest, Accel | 2025 |
| Paar Autonomy | ₹3.5 Cr pre-seed (later ₹10 Cr) | Venture Catalysts (pre-seed lead) | check |
| Armory (counter-drone) | ₹13 Cr | — | check |
| ASTRM Intelligence Labs | $8.3M | Elevation Capital, Meraki Labs | Dec 2026 |
| Vayudh | $10M | Dharana Capital | Apr 2025 |
| Raphe mPhibr | $100M Series B | General Catalyst | Jun 2025 |

### Suggested tiers

- **Tier 1 (recent pre-seed or seed defence-tech activity):** Speciale Invest, Accel, Venture Catalysts, Elevation Capital, Dharana Capital (check stage fit).
- **Tier 2 (India Deep Tech Alliance members; dual-use defence is in scope):** Ideaspring Capital, Blume Ventures, Kalaari Capital, Chiratae Ventures, Celesta Capital, YourNest, Info Edge Ventures, Activate AI, Tenacity Ventures. Also Meraki Labs.
- **Later-stage relationships (start monthly updates now; "lines, not dots"):** Premji Invest, Gaja Capital, Udtara Ventures (₹250 Cr growth fund), General Catalyst, Singularity Holdings.
- **Angels:** domain angels (former service officers, former DRDO or PSU leaders, defence founders). They add credibility and warm intros.

---

## 10. Non-dilutive capital (check the current cycles)

| Program | Up to | Notes |
|---|---|---|
| iDEX DISC / Open Challenge | **₹1.5 crore** | Responds to published problem statements; paid in milestone tranches |
| iDEX Prime | **₹10 crore** | For larger challenges |
| ADITI | **₹25 crore** (≤50% of the product development budget) | The official window was FY24–FY26, but ADITI 4.0 was listed in 2026. **Confirm it has been renewed.** |
| DRDO Technology Development Fund (TDF) | **₹50 crore per project**, grant up to 90% of project cost | The cap was raised from ₹10 crore in Jun 2022. Check tdf.drdo.gov.in. |
| Drone incentive scheme | ₹2,000 crore total (reported) | Planned as of Jul 2025. **Not confirmed launched.** |

**Pitch angle:** a grant win is outside validation. Put it on slide 10 as leverage: "₹`[X]` equity + ₹`[Y]` grant = `[N]` months."

---

## 11. Monthly investor update template (5-15 format)

Send it to existing investors **and warm prospects**: monthly normally, every two weeks during an active raise.

```
Subject: [Company] – [Month YYYY] update – [one-line headline]

TL;DR: [2–3 sentences, with one key number]

Key metrics
- Runway: [N] months | Monthly burn: ₹[X] lakh
- Milestones hit vs. plan: [x of y]
- Pipeline: [n] RFIs/tenders responded to | [n] trials scheduled | [n] grants applied / [n] won
- Domestic content (by bill-of-materials value): [X]%
- User conversations this month: [n]

Highlights (2–3, each with a number)
Lowlights (1–2): [issue] → [what happens if unaddressed] → [plan, owner, date]
Where I need help (3–5 specific asks): "Intro to [named person] at [named organisation], because [reason]"
Team: [hires / open roles]
Next month: [1–2 priorities]
```

---

## 12. What I need from you to make this company-specific

Answer these (from the plugin's `/build-narrative` interview), and the placeholders above can be filled with your real story:

1. What does the company do, in one sentence? Who is the **user** and who is the **buyer**?
2. What do you believe about this market that most people don't? **How did you learn it** (the specific experience)?
3. What exists today (prototype status), and who has seen it demonstrated?
4. What validation do you have: letters of interest, grant applications or wins, trial invitations, user conversations (how many)?
5. Team: founders' backgrounds, advisors, and why you specifically.
6. Raise: target amount, current runway, existing investors or angels, and the milestones this round funds.
7. Which segment is your wedge, and which is the expansion?
8. What's your current domestic-content percentage by bill-of-materials value?
9. What's the biggest risk, and how are you reducing it?

**Confidentiality:** decks get forwarded. Keep sensitive or restricted information out of any version you send cold, and share it only under the appropriate agreements and rules.

---

## Sources

- Plugin: [tjboudreaux/cc-skills-vc-fundraising](https://github.com/tjboudreaux/cc-skills-vc-fundraising)
- Mission Sudarshan Chakra: [Business Standard, 15 Aug 2025](https://www.business-standard.com/external-affairs-defence-security/news/pm-unveils-mission-sudarshan-chakra-pushes-for-made-in-india-jet-engines-125081501136_1.html); [IDSA monograph (2026)](https://idsa.in/wp-content/uploads/2026/01/book-MISSION-SUDARSHAN-CHAKRA-2026.pdf)
- SAKSHAM C-UAS grid: [The Tribune](https://www.tribuneindia.com/news/india/indian-army-approves-saksham-counter-uas-grid-to-enhance-drone-detection-neutralisation-capabilities); [Vision IAS / Economic Times summary](https://dce.visionias.in/upsc-daily-news-summary/article/2025-10-10/the-economic-times/security/indian-army-deploys-saksham-system-for-real-time-counter-drone-defence)
- Indrajaal ₹100 crore contracts: [Aviation & Defence Universe](https://www.aviation-defence-universe.com/india-advances-into-autonomous-counter-drone-capabilities-as-indrajaal-secures-100-crore-mod-contracts)
- Budget FY27: [Business Today, 1 Feb 2026](https://www.businesstoday.in/union-budget/story/union-budget-2026-defence-gets-all-time-high-of-rs-785-lakh-crore-after-15-jump-where-the-money-goes-514048-2026-02-01); [IDSA analysis](https://idsa.in/publisher/issuebrief/ministry-of-defence-2026-27-budget-estimates-an-analysis)
- Component restrictions: [Dawn / Reuters (2023)](https://www.dawn.com/news/1769076/india-bars-makers-of-military-drones-from-using-chinese-parts); [Outlook India: DFI's 689 tenders](https://www.outlookindia.com/national/chinese-drone-components-indian-army-tenders-dfi-689-procurement-notices); [ThePrint](https://theprint.in/defence/intel-agencies-flag-chinese-components-in-drones-procured-army-to-formulate-new-policy/2252367)
- Defence exports FY26: [Outlook India](https://www.outlookindia.com/national/indias-defence-exports-hit-record-high-of-rs-38424-crore-in-fy26); [News On AIR](https://www.newsonair.gov.in/ministry-of-defence-reports-record-defence-exports-of-%e2%82%b938424-crore-in-fy-2025-26)
- Draft DAP 2026: [IDRW](https://idrw.org/dap-2026-introduces-fast-track-procurement-to-bridge-the-valley-of-death-for-defence-startups/)
- Drone incentive (planned): [Business Standard / Reuters, Jul 2025](https://www.business-standard.com/external-affairs-defence-security/news/india-plans-2-000-cr-drone-incentive-after-pakistan-conflict-sources-say-125070400471_1.html)
- C-UAS market: [MarketsandMarkets](https://www.marketsandmarkets.com/Market-Reports/counter-cuas-systems-market-4197284.html); [Barchart press release](https://www.barchart.com/story/news/35930666/counterunmanned-aircraft-system-cuas-market-worth-2031-billion-by-2030-at-a-cagr-of-251)
- India drone market: [MarketsandMarkets](https://www.marketsandmarkets.com/Market-Reports/india-drone-market-136782206.html)
- Funding climate: [Free Press Journal (Tracxn 2025)](https://www.freepressjournal.in/business/indias-defence-technology-sector-hits-record-247-million-funding-in-2025-cumulative-total-reaches-711-million); [YourStory: ASTRM / Tracxn 2026](https://yourstory.com/2026/12/astrm-intelligence-labs-bags-83m-to-build-ai-powered-battlefield-tech); [YourStory: India tech 9M 2026](https://yourstory.com/2026/09/indias-tech-cos-raise-usd-103b-in-2026-tracxn-report)
- Comparable rounds: [Inc42: Unmannd](https://inc42.com/?p=533386); [Entrepreneur: Paar Autonomy](https://india.entrepreneur.com/?p=87514); [Entrackr: Paar Autonomy ₹10 Cr](https://entrackr.com/snippets/deep-tech-defence-startup-paar-autonomy-raises-rs-10-cr-12751873); [Entrepreneur: Armory](https://india.entrepreneur.com/?p=82600); [YourStory: Vayudh](https://yourstory.com/2025/04/defence-tech-firm-vayudh-secures-10m-in-funding-dharana-capital); [TechCrunch: Raphe mPhibr](https://techcrunch.com/2025/06/25/indian-drone-startup-raphe-mphibr-raises-100m-as-military-uav-demand-soars/)
- India Deep Tech Alliance: [TechCrunch, Sep 2025](https://techcrunch.com/2025/09/01/u-s-and-indian-vcs-just-formed-a-1b-alliance-to-fund-indias-deep-tech-startups/); [TechCrunch, Nov 2025](https://techcrunch.com/2025/11/04/nvidia-qualcomm-join-u-s-indian-vcs-to-help-build-indias-next-deep-tech-startups/); [Entrepreneur: Udtara Ventures](https://india.entrepreneur.com/?p=93917)
- Grants: [iDEX DISC](https://idex.gov.in/disc-category/43); [ADITI scheme (PDF)](https://www.idex.gov.in/uploads/page/aditi_scheeme.pdf); [Business Standard: TDF raised to ₹50 crore](https://business-standard.com/article/economy-policy/defence-ministry-s-tech-development-fund-cap-raised-five-fold-to-rs-50-cr-122060900083_1.html)
- Aero India 2027: [PIB](https://pib.gov.in/PressReleasePage.aspx?PRID=2305993); [Swarajya](https://swarajyamag.com/defence/aero-india-2027-to-be-held-in-bengaluru-from-8-12-february-exhibitor-registrations-commences-today)

*Figures are as reported by the sources above. Vendor market estimates and draft policies are flagged where they appear. Re-verify every number before it goes into a deck.*
