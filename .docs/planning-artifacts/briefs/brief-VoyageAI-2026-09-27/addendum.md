---
title: "Addendum: VoyageAI Product Brief"
created: 2026-09-27
updated: 2026-09-27
---

# Addendum: VoyageAI Product Brief

Supporting detail for the PRD and architecture that does not belong in the brief itself.

## Landscape research (web research digest, 2026-09-27)

_Collected by automated web search. Check the sources before citing them in the course report._

### Comparable tools

| Tool | What it does | GenAI / agentic angle |
|---|---|---|
| Veson IMOS | Industry-standard voyage management: estimates, ops, laytime, claims | Claims CoCaptain (2025) flags demurrage triggers from statement-of-facts (SOF) events; conversational CoCaptain on the unified platform (2026) |
| ZeroNorth | Voyage optimisation, bunkers, emissions | Propel (Aug 2026): agentic AI that generates and updates voyage plans |
| Sofar Wayfinder | Weather routing and speed optimisation | Voyage Simulator (2025) compares voyage plans; optimisation-based, not LLM explanation |
| Bearing AI | ML models of vessel performance and fuel, integrated in StormGeo | Markets "LLM reasoning with maritime context" |
| Wärtsilä Navi-Port | Just-In-Time arrival through ship–port coordination | None found |
| Kongsberg Vessel Insight / DNV Veracity | Vessel data infrastructure and assurance | None found for scenario tooling |
| Windward | Maritime risk and compliance intelligence | MAI Expert (2024): GenAI risk summaries |
| Kpler | Trade flows, AIS | Kpler Copilot; Kpler MCP server |
| Signal Ocean | Chartering and market platform | Skipper (2026): natural-language questions on ETAs, congestion, profitability |
| Portcast | Predictive ETAs and risk visibility | None confirmed |
| Shipnext | Marketplace with a free voyage calculator | NLP to parse emails |

**Gap:** existing LLM assistants either answer questions about data (Skipper, Copilot, CoCaptain) or automate tasks (Propel). Scenario tools (Wayfinder) optimise but do not explain. No tool was found that is built around LLM-explained trade-offs between disruption scenarios at port-call level, with a human making the decision. This is a gap in the landscape, not a moat: large vendors could close it quickly.

### Domain concepts to model when a delay happens

- **Laytime/demurrage:** a delay at a berth uses up laytime, and every hour beyond it costs demurrage, so the delay moves cost between owner and charterer.
- **Charter party speed/consumption warranties:** speeding up or slow steaming against the warranted figures can lead to claims.
- **JIT / virtual arrival:** if the next berth is late anyway, slowing down saves fuel compared with sailing fast and then waiting (BIMCO JIT clause).
- **Berth windows and congestion:** missing a window can create waiting time far longer than the original delay, and it carries through to later port calls.
- **CII / EU ETS:** fuel consumption rises roughly with the cube of speed, so recovering time costs emissions rating and ETS allowances (BIMCO CII clause).
- **Bunker cost:** usually the largest variable voyage cost and the main term in the speed-up / slow-steam / wait trade-off.

### Open data for the prototype

- UN/LOCODE port codes (CSV): https://github.com/datasets/un-locode
- World Port Index (NGA Pub 150), port characteristics
- Upply open seaport dataset: https://opendata.upply.com/seaports
- Sea-route distances: searoute-py, searoute-js, Eurostat SeaRoute
- IMF PortWatch: daily port calls and chokepoint disruptions (CSV/API): https://portwatch.imf.org/
- UNCTADstat: port call statistics, median time in port
- EU MRV (EMSA THETIS): per-ship annual fuel, CO2 and distance figures, a basis for simulated consumption

### Sources

- Veson claims AI: https://www.globenewswire.com/news-release/2025/05/29/3090196/0/en/Veson-Nautical-Expands-IMOS-Platform-with-AI-Powered-Claims-Management.html
- Veson platform: https://veson.com/news/veson-nautical-introduces-unified-platform/
- ZeroNorth Propel: https://www.zeronorth.com/press/zeronorth-introduces-propel
- Sofar Voyage Simulator: https://www.sofarocean.com/posts/introducing-wayfinder-voyage-simulator
- Bearing / StormGeo: https://stormgeo.com/insights/stormgeo-adds-bearing-ai-to-its-growing-partner-network
- Wärtsilä Navi-Port: https://www.wartsila.com/marine/products/port-optimisation/jit-naviport
- Windward MAI Expert: https://www.prnewswire.com/news-releases/windward-unveils-mai-expert-a-first-of-its-kind-maritime-ai-virtual-agent-powered-by-generative-ai-to-optimize-global-trade-and-risk-management-302184249.html
- Kpler AI: https://www.kpler.com/solutions/ai
- Signal Ocean Skipper: https://splash247.com/signal-ocean-rolls-out-ai-assistant-skipper/
- Shipnext calculator: https://shipnext.com/news/shipnext-launches-its-upgraded-voyage-calculator-and-its-absolutely-free-of-charge
- Gard CII clause: https://gard.no/articles/new-cii-clause-advice-to-owners-and-charterers/
- HFW on EEXI/CII charter parties: https://www.hfw.com/insights/Reducing-international-shippings-carbon-intensity-through-the-IMOs-EEXI-and-CII-charterparty-implications-and-challenges/
