# Orbit — Initial Source List

Curated sources to seed the database. Every source must pass a relevance bar — high signal, low noise.
Add/edit sources via the admin UI at runtime. This document is the reference list for the initial DB seed.

MVP sources (Sub-Phase 1.2): **GitHub + YouTube**
Remaining sources added one at a time in Sub-Phase 1.5.

---

## GitHub (MVP)

| Name | URL | Notes |
|---|---|---|
| GitHub Trending (Python, daily) | `https://github.com/trending/python?since=daily` | Catches most AI/ML repos |
| GitHub Trending (all languages, daily) | `https://github.com/trending?since=daily` | Broader sweep |

Use GitHub API with `GITHUB_TOKEN` for higher rate limits (5000 req/hr vs 60).

---

## YouTube (MVP)

Curated channels only — not keyword search. Every channel here consistently publishes high-quality AI content.

| Name | Channel URL | Focus |
|---|---|---|
| Andrej Karpathy | `https://www.youtube.com/@AndrejKarpathy` | Deep learning, LLMs |
| Yannic Kilcher | `https://www.youtube.com/@YannicKilcher` | Paper walkthroughs |
| Two Minute Papers | `https://www.youtube.com/@TwoMinutePapers` | Research summaries |
| AI Explained | `https://www.youtube.com/@aiexplained-official` | Model releases, trends |
| Lex Fridman | `https://www.youtube.com/@lexfridman` | Long-form researcher interviews |
| Google DeepMind | `https://www.youtube.com/@Google_DeepMind` | Official research releases |
| Anthropic | `https://www.youtube.com/@anthropic-ai` | Official releases |

Use YouTube Data API v3 with `YOUTUBE_API_KEY`. Fetch videos published in last 24h per channel.

---

## Reddit (Sub-Phase 1.5)

| Name | URL | Notes |
|---|---|---|
| r/MachineLearning | `https://reddit.com/r/MachineLearning` | Research community, papers |
| r/LocalLLaMA | `https://reddit.com/r/LocalLLaMA` | Open-weight models, local inference |
| r/artificial | `https://reddit.com/r/artificial` | Broader AI news |

Use PRAW (Python Reddit API Wrapper). Filter top posts from last 24h.

---

## X.com (Sub-Phase 1.5)

Curated accounts only — not keyword search (too noisy).

| Name | Handle | Focus |
|---|---|---|
| Andrej Karpathy | `@karpathy` | Deep learning, LLMs |
| Yann LeCun | `@ylecun` | Research, Meta AI |
| Demis Hassabis | `@demishassabis` | DeepMind, AGI |
| Sam Altman | `@sama` | OpenAI updates |
| Dario Amodei | `@DarioAmodei` | Anthropic updates |
| Jim Fan | `@drjimfan` | Embodied AI, robotics |
| Hugging Face | `@huggingface` | Model releases, datasets |
| OpenAI | `@OpenAI` | Official updates |
| Anthropic | `@AnthropicAI` | Official updates |

Use X API v2 bearer token (read-only). Fetch last 24h of tweets per account.

---

## arXiv (Sub-Phase 1.5)

| Feed | URL | Notes |
|---|---|---|
| cs.AI — Artificial Intelligence | `https://arxiv.org/rss/cs.AI` | Core AI papers |
| cs.LG — Machine Learning | `https://arxiv.org/rss/cs.LG` | ML papers |
| cs.CL — Computation & Language | `https://arxiv.org/rss/cs.CL` | NLP, LLMs |
| cs.CV — Computer Vision | `https://arxiv.org/rss/cs.CV` | Vision models |

RSS feeds — no API key required.

---

## Conferences (Sub-Phase 1.5)

| Conference | URL | Frequency |
|---|---|---|
| NeurIPS | `https://neurips.cc` | Annual (Dec) |
| ICML | `https://icml.cc` | Annual (Jul) |
| ICLR | `https://iclr.cc` | Annual (May) |
| CVPR | `https://cvpr.thecvf.com` | Annual (Jun) |

Scrape accepted paper lists when published. Check monthly.

---

## LLM Model Release Blogs (Sub-Phase 1.5)

| Organization | Blog URL |
|---|---|
| OpenAI | `https://openai.com/blog` |
| Anthropic | `https://www.anthropic.com/news` |
| Google DeepMind | `https://deepmind.google/discover/blog` |
| Meta AI | `https://ai.meta.com/blog` |
| Mistral | `https://mistral.ai/news` |
| Hugging Face | `https://huggingface.co/blog` |

---

## Source Quality Rules

- Every source reviewed manually before activation
- Source producing >30% irrelevant items should be paused and reviewed
- Deprecated sources are never deleted — kept for audit
- YouTube channels and X accounts are hand-picked — no algorithmic addition
