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

<p align="center"><a href="#try-it-in-a-minute">Try it</a> · <a href="#ask-the-rules-answers-with-a-source-on-every-sentence">Ask the rules</a> · <a href="#what-is-inside">What is inside</a> · <a href="#use-it-from-your-ai">Use it from your AI</a> · <a href="#run-your-own-copy">Run your own copy</a> · <a href="README.tr.md">Türkçe</a></p>

A compliance question usually starts the same way: someone opens a dozen government sites and reads. Polimetrics does the first pass. Describe your company, and it lists the obligations you are likely to have, the regulator behind each one and the legal basis.

For a mid-sized e-commerce company that is **67 candidate obligations from 8 regulators, 24 of them critical**, picked from 143 rules that an analyst approved. A sole proprietorship gets 37. A tobacco producer gets 89.

## Try it in a minute

Open the [compliance map](https://polimetrics.vercel.app/en/map/), pick one of the nine sample companies or describe your own, and export the list as CSV. The matching runs in your browser with plain rules: no AI, and your company details are never sent anywhere.

<img src=".github/harita.png" alt="The compliance map with the e-commerce sample selected" width="100%">

## Ask the rules: answers with a source on every sentence

**58 rule citations, zero invented sources. 18 out of 18 questions the catalogue cannot answer were turned down. On a laptop, with nothing spent on an API.**

Language models answer legal questions with confidence, and sometimes make up the article they cite. Here the model writes from the rules put in front of it, not from memory. The relevant ones are found first among the 143, the model sees only those, and a separate program checks every rule code and every number it writes. An answer that fails the check never reaches the screen.

<img src=".github/sor.png" alt="The ask page in Turkish: a data leak question answered with 72 hours, with the rule text and Law 6698 as its legal basis below" width="100%">

> **Question (asked in Turkish):** Our customer data leaked. Whom do I notify, and within how many hours?
> **Answer:** In a personal data breach, the Board must be notified within 72 hours at the latest. `kvkk-ihlal`
> **Legal basis:** Law no. 6698, art. 12/5

### Behind the curtain

```mermaid
flowchart LR
  S["Everyday question"] --> A["Search by meaning<br/>bge-m3 + Chroma"]
  S --> K["Search by words<br/>BM25"]
  A --> B["8 closest rules"]
  K --> B
  B -->|"not close enough"| Y["Not in this catalogue"]
  B --> M["Local model writes<br/>gemma4:e4b"]
  M -->|"no rule fits"| Y
  M --> D{"Code checks:<br/>are the sources and<br/>numbers in the rules?"}
  D -->|"pass"| C["Answer with sources"]
  D -->|"fail, one retry"| M
```

- **The rules learned everyday language.** The law says "deposit taking"; people say "I hold other people's money". A local model wrote 5 everyday questions for each rule. On the 16 tuning questions, hit rate for search by meaning went from 0.81 to 1.00.
- **The legal basis does not come from the model.** The law and article under each answer are copied straight from the catalogue.
- **Your question stays on your computer.** By default both search and model run locally. If you choose Claude with your own key, the question text goes to Anthropic and the page says so. That path has not been tried against the real API yet.

### Report card

We wrote the questions ourselves, before running any search. We tuned on 24, then ran the other 60 once.

| 60 test questions | Result |
|---|---|
| Answer rests on the right rule | **41/42** |
| Unanswerable question turned down | **18/18** |
| Invented rule codes shown | **0/58** |
| Right rule in the top 5 (meaning / BM25 / combined) | 0.929 / 0.929 / 0.905 |
| MRR (meaning / BM25 / combined) | 0.809 / 0.808 / 0.806 |
| Median time per question (laptop, CPU only) | 13.7 s |
| API cost per question | 0 |

**The bad grades are here too.** We compared all 42 answers with the rule text: 3 cite the right rule but distort it (one presents a request the company must answer in 30 days as the regulator's job), and 1 answers from the wrong topic. The AI tool used in development did that comparison, not a lawyer. The check catches invented sources, not this kind of error, which is why the rule's own text sits under every answer. Combined search did not beat either single method; the gap is one question. Every question and answer is open: [`rag/olcum`](rag/olcum).

### Try it yourself

It is not on the live site; it runs on your own computer. It is separate from the matching on the map, which still uses plain rules. The questions and the page are in Turkish.

1. Install [Ollama](https://ollama.com) and run `ollama pull gemma4:e4b`. Without a model you get the list of matching rules only.
2. Install [uv](https://docs.astral.sh/uv/) and open `rag\baslat.bat` (Windows). It installs the packages and opens `/sor`. The first run downloads a few GB, and the first answer after each start can take a minute or two.
3. From the command line: `python -m rag "your question"`. From code: `POST /sor`.

Source: [`rag/`](rag). Search is in [`arama.py`](rag/arama.py), the flow in [`cevap.py`](rag/cevap.py), the check in [`dogrula.py`](rag/dogrula.py).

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

## Limits

The list is a set of candidates, not legal advice. Check every item with your lawyer or the regulator before you act on it. The catalogue covers Turkish law; EU items appear in the radar only.

---

Built by [Furkan Akduman](https://flyerfukas.github.io): I build AI systems that check their own work. [More projects](https://github.com/FlyerFukas) · [LinkedIn](https://www.linkedin.com/in/furkanakduman/)
