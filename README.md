# FLASH Intelligence × Palantir Foundry & AIP Reference Connector

Reference integration blueprint connecting **Palantir Foundry Ontology v2 (`foundry-platform-sdk` / OSDK)**, **Data Connection REST/Webhooks**, and **Ontology MCP (OMCP)** workflows with **FLASH Intelligence** (`https://flash.zone`) — a deterministic startup survival, burn-multiple, and capital-readiness modeling engine (`CAMP × RALT`).

## Why This Exists for Palantir AIP & Institutional Capital Workflows

Institutional investors, PE/CVC operating teams, and enterprise accelerators using **Palantir AIP Portfolio Manager** unify CRM, financial feeds, and unstructured founder documents inside a governed **Foundry Ontology** — but still need reproducible, deterministic survival modeling and capital-efficiency scoring inside their AIP Logic and Workshop decision loops.

This connector bridges the two cleanly with zero customer data duplication:

```
┌───────────────────────────────────────────────┐        OAuth 2.0 / OSDK / Webhooks       ┌────────────────────────────────────────┐
│        Customer Palantir Foundry / AIP        │ ◄──────────────────────────────────────► │        FLASH Intelligence Cloud        │
│                                               │                                          │           https://flash.zone           │
│ • Foundry Ontology (PortfolioCompany,         │  1. Read governed portfolio KPIs         │                                        │
│   CapitalRunwayDiagnostic)                    │  2. Invoke live Streamable HTTP MCP      │ • Live MCP: https://api.flash.zone/mcp │
│ • AIP Logic / AIP Agent Studio / Workshop     │     (simulate_runway_survival,           │   - simulate_runway_survival           │
│ • Ontology MCP (OMCP) & Data Connection       │      benchmark_burn_decile,              │   - benchmark_burn_decile              │
│   REST API Source / Webhooks                  │      score_company_readiness)            │   - score_company_readiness            │
│ • Governed Action: ApplyFlashSurvivalDiagnostic│  3. Write audited diagnostic back        │ • Deterministic CAMP × RALT Engine     │
└───────────────────────────────────────────────┘                                          └────────────────────────────────────────┘
```

## Included Artifacts

| File | Purpose |
| :--- | :--- |
| [`connector.py`](connector.py) | Production Python connector built on official `foundry-platform-sdk` (`ConfidentialClientAuth` OAuth 2.0 with auto-refresh + `UserTokenAuth` dev mode), Ontology v2 reads/Actions, and live `https://api.flash.zone/mcp` JSON-RPC 2.0 client. |
| [`ontology/flash_venture_ontology.yaml`](ontology/flash_venture_ontology.yaml) | Foundry Ontology blueprint (`PortfolioCompany`, `CapitalRunwayDiagnostic`, Link Types, and audited `ApplyFlashSurvivalDiagnostic` Action Type). |
| [`webhook/data_connection_rest_source.json`](webhook/data_connection_rest_source.json) | Ready-to-import Foundry **Data Connection REST API Source & Webhook** spec calling `https://api.flash.zone/mcp`. |
| [`test_connector.py`](test_connector.py) | Automated unit + live `https://api.flash.zone/mcp` verification suite. |

## Quick Verification

```bash
pip install -r requirements.txt
python3 test_connector.py
```

## Security & Data Governance

- **OAuth 2.0 Least Privilege:** Uses `ConfidentialClientAuth` with automatic token refresh and scoped `api:ontologies-read` / `api:ontologies-write` grants.
- **Zero Data Duplication or Training:** Stateless per-request evaluation; zero cross-tenant metadata pooling and zero model training on customer Foundry data.
- **Official MCP Registry:** `io.github.Flashintelligence/flash-venture-intelligence` (`https://api.flash.zone/mcp`).

## Contact

**FLASH Intelligence** — Partnerships & Engineering (`eden@flash.zone` · `https://flash.zone`)
