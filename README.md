# Polimetrics

<p align="center">
  <img src=".github/kapak.gif" alt="An e-commerce company profile is matched against 143 approved rules: 67 candidate obligations across 8 regulators, 24 of them critical" width="100%">
</p>

<p align="center"><b>Which Turkish and EU rules apply to your company, and what changed this week?</b></p>

<p align="center">
  <a href="https://polimetrics.vercel.app/en/"><img src="https://img.shields.io/badge/live_site-0E1B2C?style=for-the-badge" alt="Live site"></a>
  <a href="https://polimetrics.vercel.app/en/method/"><img src="https://img.shields.io/badge/MCP-read--only-C8102E?style=for-the-badge" alt="MCP server"></a>
  <a href="https://polimetrics.vercel.app/veri/index.json"><img src="https://img.shields.io/badge/open_data-JSON-D9A441?style=for-the-badge" alt="Open JSON data"></a>
</p>

<p align="center"><a href="#try-it-in-a-minute">Try it</a> · <a href="#what-is-inside">What is inside</a> · <a href="#use-it-from-your-ai">Use it from your AI</a> · <a href="#run-your-own-copy">Run your own copy</a> · <a href="README.tr.md">Türkçe</a></p>

A compliance question usually starts the same way: someone opens a dozen government sites and reads. Polimetrics does the first pass. Describe your company, and it lists the obligations you are likely to have, the regulator behind each one and the legal basis.

For a mid-sized e-commerce company that is **67 candidate obligations from 8 regulators, 24 of them critical**, picked from 143 rules that an analyst approved. A sole proprietorship gets 37. A tobacco producer gets 89.

## Try it in a minute

Open the [compliance map](https://polimetrics.vercel.app/en/map/), pick one of the nine sample companies or describe your own, and export the list as CSV. The matching runs in your browser with plain rules: no AI, and your company details are never sent anywhere.

<img src=".github/harita.png" alt="The compliance map with the e-commerce sample selected" width="100%">

## What is inside

**Weekly radar.** Signals on digital markets, competition, personal data and EU green rules, from Türkiye and the EU. Week 51 of 2026 has 85 of them: 40 from official sources, 45 from the press, grouped into 64 separate developments. Press items are labelled, because they are not official confirmation.

<img src=".github/radar.png" alt="Weekly radar for 14 to 20 December 2026: 85 signals, 40 official and 45 press" width="100%">

**Compliance map.** 143 obligation templates, each with the rule, its legal basis, the regulator, a priority and the conditions that trigger it. Most come from the Ministry of Trade, the tobacco and alcohol authority, the ICT authority (BTK), the revenue administration, the labour ministry and the data protection authority (KVKK).

**Open data.** Everything is plain JSON with CORS open, so another site or a spreadsheet can read it directly: [data index](https://polimetrics.vercel.app/veri/index.json), [this week](https://polimetrics.vercel.app/veri/hafta/2026-W51.json), [obligations in Turkish](https://polimetrics.vercel.app/veri/profil.json) and [in English](https://polimetrics.vercel.app/veri/profil.en.json).

**A weekly bot.** A GitHub Action reads seven public RSS feeds every Monday (KVKK, the Competition Authority, the European Commission, EDPB, the Council of the EU, Anadolu Agency and Euractiv) and commits new signals. It works without any key. With a free Gemini key it also tags each item.

## Use it from your AI

The site is also an MCP server: `https://polimetrics.vercel.app/mcp`. Read-only, no sign-in. Add it to Claude, Cursor or any MCP client and ask "what changed in EU data rules this week?" It has five tools: the data index, the weekly radar (filter by week, Türkiye or EU, official or press), the obligation templates, the sample profiles and the matching rule. The server never receives your company profile; your client does the matching with the same rule the site uses.

For language models there is also [llms.txt](https://polimetrics.vercel.app/llms.txt).

## Run your own copy

It is a static site plus one serverless function, so it runs on the free tier of Vercel.

1. Fork this repository and import it in Vercel. Framework preset: Other. `vercel.json` sets up the rest.
2. Optional: add a free Google AI Studio key as the `GEMINI_API_KEY` repository secret. Without it the bot falls back to rule-based tagging.
3. Local preview: `pip install fastapi uvicorn`, then `python -m uvicorn dev_server:app --port 8788`. It mirrors the Vercel routes, including `/mcp`.

## Ask the rules (RAG, local only)

Ask in everyday Turkish, for example "our customer data leaked, whom do I notify and within how many hours?", and the answer comes from the 143 rules. Each sentence carries the code of the rule it rests on, with the rule text and its legal basis below. If no rule fits, it says the catalogue has no answer. This is separate from the matching on the map, which still uses plain rules. It is not on the live site.

**Run it:** `rag\baslat.bat` (Windows, needs [uv](https://docs.astral.sh/uv/)) installs the packages and opens `/sor`. For written answers, run `ollama pull gemma4:e4b` first; without a model you get the list of matching rules. The first run downloads a few GB, and the first answer after each start can take a minute or two. From the command line: `python -m rag "your question"`. From code: `POST /sor`.

**How it works:** the question is searched by meaning (bge-m3 and Chroma) and by shared words (BM25). A LangGraph flow passes the 8 closest rules to the model. Code then checks that every rule code and every number in the answer appears in those rules; an answer that fails is not shown. You can also choose Claude with your own key, in which case the question text goes to Anthropic. That path has not been tried against the real API yet.

**Measurement:** we wrote the questions ourselves, before running any search. 24 were used for tuning. The numbers below come from the other 60, of which 18 have no answer in the catalogue.

| Search (42 questions) | Hit@5 | MRR |
|---|---|---|
| Meaning only | 0.929 | 0.809 |
| BM25 only | 0.929 | 0.808 |
| Combined (in use) | 0.905 | 0.806 |

| Answers (gemma4:e4b, local) | Result |
|---|---|
| Answer rests on the right rule | 41/42 |
| Unanswerable question refused | 18/18 |
| Invented rule codes shown | 0/58 |
| Median time per question (laptop, CPU only) | 13.7 s |
| API cost per question | 0 |

**Weak points:** combined search did not beat either single method here; the gap is one question, so this sample cannot say which is better. All 42 answers were compared with the rule text: 3 cite the right rule but distort it (one presents a request the company must answer in 30 days as the regulator's job), and 1 answers from the wrong topic. The AI tool used in development did that comparison, not a lawyer. The code check catches invented sources, not this kind of error, which is why the rule text itself is shown under every answer. Details: [`rag/olcum`](rag/olcum).

## Limits

The list is a set of candidates, not legal advice. Check every item with your lawyer or the regulator before you act on it. The catalogue covers Turkish law; EU items appear in the radar only.

---

Built by [Furkan Akduman](https://flyerfukas.github.io): I build AI systems that check their own work. [More projects](https://github.com/FlyerFukas) · [LinkedIn](https://www.linkedin.com/in/furkanakduman/)
