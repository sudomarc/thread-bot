# Creator Style Guide — trained on @marco__po's own Threads data

This guide distills what actually performed on Patrick's Threads account
(@marco__po, bio "Learning cybersecurity", 127 followers at analysis time) so
Thread Bot writes in his voice instead of generic tech-account copy. The short
operational version lives in `CREATOR_STYLE_GUIDE` in `strategy_runner.py` and
is appended to every editorial brief; this document is the evidence and the
reasoning behind it.

## Data and method

- Period analysed: **2026-09-12 → 2026-12-11** (90 days, Africa/Conakry).
- Sources: account insights (views/likes/replies/reposts/quotes), the
  most-viewed and most-liked post rankings for the period, and a manual read
  of the 20 most recent own posts (2026-10-03 → 2026-12-10). Replies to other
  people's posts were excluded from post-level conclusions; parent-post
  metrics were never attributed to Patrick.
- Period totals: **107,350 views, 769 likes, 176 replies, 10 reposts,
  3 quotes, +11 net followers.**
- **99.9% of views (107,244) came from non-followers.** Discovery, not the
  existing audience, is the engine: 56.0% of views from the Threads feed,
  32.7% from Instagram recommendations, 8.3% from permalinks, only 1.1% from
  the profile. Every post must make sense to a stranger with zero context.
- Performance is extremely concentrated: the top 2 posts produced 66% of the
  period's views, the top 3 produced 73%. One post produced 56% of all likes.
  The median recent post gets about 2 likes. Treat the winners as directional
  signals, not formulas — most posts will stay small, and that is normal.

## What the winners have in common

| Post (paraphrased) | Date | Views | Likes | Replies |
|---|---|---:|---:|---:|
| Platform update news: One UI 9 / Android 17 rollout, device order | 2026-09-17 | 40,783 | 74 | 9 |
| Emotional comeback to a beloved tool (Firefox), with image | 2026-10-25 | 30,451 | 428 | 21 |
| One-word identity question ("Linux ?") | 2026-12-10 | 7,200 | 82 | 53 |
| Playful security scenario (remote access, "what should I do?") | 2026-12-04 | 2,939 | 12 | 12 |
| Single-word statement ("Linux") | 2026-10-22 | 2,166 | 12 | 3 |
| Same Firefox theme, text-only, no comeback arc | 2026-10-09 | 1,620 | 1 | 1 |
| Debate question: is vibe coding real programming? | 2026-09-17 | 1,387 | 3 | 2 |
| Relatable complaint: vibe coding is a nightmare | 2026-11-25 | 1,059 | 7 | 4 |
| Confession question: reverse-engineering a friend's app | 2026-11-20 | 968 | 1 | 4 |
| Follow-up device news: One UI 9 on Galaxy A17 | 2026-11-09 | 674 | 15 | 3 |
| Tribal comparison question: iPhone users vs Android | 2026-09-15 | 673 | 3 | 45 |

### 1. Identity and allegiance, with emotion (likes engine)

The Firefox comeback is the account's defining post: a named tool, a
betrayal-and-return story arc in two short lines, crying emojis, an image, and
a brand mention. It earned 428 likes — more than everything else combined.
The same theme posted text-only two weeks earlier, without the comeback arc,
got 1 like. Lesson: the topic alone does nothing; **the personal arc plus a
visual** does the work. Tech tribalism (Firefox vs Chrome, Linux, Android vs
iPhone) is this audience's native language.

### 2. Concrete platform news (views engine, weak conversion)

The One UI 9 rollout post is the most-viewed of the period (40,783) but
converted poorly: 74 likes, 9 replies. Specificity drove it — version number,
OS name, exact device order, who gets it next. The follow-up for one device
(674 views, 15 likes) shows the same format at normal scale. News buys
discovery, not loyalty, and it is the format most exposed to being wrong:
**every rollout/date/version claim must be source-verified before posting**
(see guardrails). Never announce a rollout from a single unverified source.

### 3. Micro-questions and open loops (replies engine)

"Linux ?" — one word and a question mark — produced 53 replies, the most of
the period. The iPhone-vs-Android question produced 45 replies on only 673
views (a 6.7% reply rate). The vibe-coding debate and the reverse-engineering
confession also over-performed on replies relative to views. Pattern: a
short, opinionated, identity-loaded question that a stranger can answer in
one sentence. Questions beat statements for conversation; statements beat
questions for likes.

### 4. Playful security scenarios (on-brand for the bio)

The remote-access joke (2,939 views, 12 replies) fits "Learning
cybersecurity" perfectly: a scenario, a naive question, room for experts to
play along. This is the safest repeatable format for the account's stated
identity — as long as it stays clearly fictional/educational (see guardrails).

## What does not work

- **Generic AI affection** ("marry Claude"-style posts): 464–622 views,
  1–2 likes, repeatedly. The AI-Threads audience does not reward it here.
- **Context-free vagueness** ("I love it so much" with an image): 370 views,
  1 like. A stranger cannot tell what "it" is, so nobody stops.
- **Link-first promotion** (tool recommendation with URL): 433 views,
  2 likes. Direct self-promotion is similarly weak: the two NETWATCH posts
  earned 3 and 6 likes and did not reach the period's top 20 by views.
  Projects must be framed as a question, scenario, or story — never as an ad.
- **Long explanatory paragraphs**: the Linux minimum-requirements essay
  (389 views, 4 likes) is the account's longest format and one of its
  weakest. Length is not depth on this account.
- **Relatable complaints without a hook or question** (app-development
  exhaustion, 465 views, 1 like) underperform the same feeling expressed as
  a debate or confession.

## Voice rules distilled from the data

1. **English, short, lowercase-casual.** Winners are 1–2 lines. The current
   3–7 line contract is the ceiling, not the target; prefer the shortest
   version that keeps the hook.
2. **One idea, one emotion.** Allegiance, betrayal, pride, frustration,
   curiosity. If a draft needs "and also", split it or cut it.
3. **Name the thing.** Firefox, Linux, One UI 9, Galaxy A17, Claude. Specific
   nouns outperform categories ("AI tools", "technology") every time here.
4. **Emoji as punctuation, not decoration.** 😭 for comic despair, 🚨 only for
   verified breaking news. Zero hashtags in every analysed post — keep it
   that way.
5. **Questions end the post, not "What do you think?"** Ask something with a
   side to pick: a tool, a camp, a confession, a scenario.
6. **Image when the post is emotional or personal.** The one image-backed
   comeback post outperformed its text-only twin by ~19× in views and 428×
   in likes. News and questions can stay text-only.
7. **First person, honest scale.** Student/builder learning in public. Never
   fake expertise, customers, revenue, or results (existing creator-safety
   rule still applies).
8. **Reply to people.** Replies are 176 of the period's interactions and the
   account's community presence; the bot drafts posts, Patrick keeps the
   conversations human.

## Format templates that fit the evidence

- **Comeback / allegiance:** "Sorry for betraying you @[tool]. 😭 / I'm coming
  back home" → new arcs only, never repeat the same tool twice.
- **Micro-question:** "[One-word identity] ?" or "[Camp A] users, what's
  stopping you from [camp B]?"
- **Verified platform news:** "🚨 [Version] is rolling out from today 👀 /
  [Device] first, [devices] next." — only with a checked source and date.
- **Security scenario:** "I have [access/situation]. What should I do? 👀" —
  fictional, educational, no real target, no instructions.
- **Confession debate:** "Am I evil if I [grey-area builder act]? 🤔"
- **Project as story:** not "here's my tool + link", but the constraint, the
  mistake, or the question the project raised, link only if asked.

## Guardrails (non-negotiable)

- **No spam, no volume games.** Keep the existing 5-posts/week cadence. One
  strong post beats five fillers; the data shows concentration, not volume,
  drives this account.
- **No invented facts.** No fake clients, numbers, rollouts, dates, or
  results. News claims need a real source in the pipeline; if unverified,
  the post does not ship. (The period's most-viewed post is exactly the kind
  of claim that must be checked.)
- **No secret solicitation, even as a joke.** Past ".env" jokes must not be
  repeated by the bot: never ask anyone for credentials, tokens, or env
  files, and never post real ones.
- **Security content stays defensive/educational.** No instructions to harm
  someone else's network or device; frame tools for networks the user owns
  or is authorised to manage.
- **Patrick reviews before anything is published.** Thread Bot generates and
  reports; publication stays a human decision. A generated draft is not a
  published post.
- **Do not chase the outlier.** The Firefox post cannot be templated weekly.
  Rotate formats, watch replies and follows — not raw views — as the quality
  signal, and record real metrics via `record_performance()` so the next
  version of this guide is trained on more data.

## Limits of this analysis

- One account, 90 days, ~20 own posts read in full plus period rankings;
  small sample, two extreme outliers. Correlations (image, timing, topic
  tag) are hypotheses, not proven causes.
- Views include Instagram-recommendation traffic the account does not
  control; follower conversion (+11 net) is the metric that matters long
  term and it is still small.
- Refresh this guide after the next 20–25 published posts with recorded
  performance, and retire any rule the new data contradicts.

## Run log

- 2026-12-11: guide merged (PR #20); first manual run requested by Patrick to email post proposals for review. Nothing is published to Threads automatically.
