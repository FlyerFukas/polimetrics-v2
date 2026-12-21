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

## Limits

The list is a set of candidates, not legal advice. Check every item with your lawyer or the regulator before you act on it. The catalogue covers Turkish law; EU items appear in the radar only.

---

Built by [Furkan Akduman](https://flyerfukas.github.io): I build AI systems that check their own work. [More projects](https://github.com/FlyerFukas) · [LinkedIn](https://www.linkedin.com/in/furkanakduman/)
