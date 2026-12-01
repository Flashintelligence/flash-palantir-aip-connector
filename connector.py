"""FLASH Intelligence x Palantir Foundry / AIP Reference Connector.

Bridges Palantir Foundry Ontology v2 APIs (`foundry-platform-sdk`), Data Connection
REST/Webhook payloads, and Ontology MCP (OMCP) workflows with FLASH Intelligence's
live deterministic startup survival engine (`https://api.flash.zone/mcp`).

Auth:
  - Production: OAuth 2.0 Confidential Client (`ConfidentialClientAuth`, auto-refresh)
  - Local Dev / CI: User Bearer Token (`UserTokenAuth`)

Required Foundry OAuth2 Scopes:
  - `api:ontologies-read`
  - `api:ontologies-write` (optional, only when applying diagnostic Actions)
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import foundry_sdk
import requests

FLASH_PARTNER_NAME = "FLASHIntelligence"
FLASH_PRODUCT_NAME = "FLASHVentureIntelligence"
FLASH_VERSION = "1.0.0"
DEFAULT_FLASH_MCP_URL = "https://api.flash.zone/mcp"
USER_AGENT = f"{FLASH_PARTNER_NAME}_{FLASH_PRODUCT_NAME}/{FLASH_VERSION}"

DEFAULT_SCOPES = [
    "api:ontologies-read",
    "api:ontologies-write",
]


@dataclass
class PalantirConnectorConfig:
    hostname: str
    ontology_api_name: str = "flash-venture-ontology"
    auth_mode: str = "oauth_confidential"  # oauth_confidential | user_token
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    user_token: Optional[str] = None
    scopes: List[str] = field(default_factory=lambda: list(DEFAULT_SCOPES))
    flash_mcp_url: str = DEFAULT_FLASH_MCP_URL

    @classmethod
    def from_env(cls) -> "PalantirConnectorConfig":
        hostname = os.environ.get("FOUNDRY_HOSTNAME", "").strip()
        if not hostname:
            raise ValueError("FOUNDRY_HOSTNAME is required (e.g. my-stack.palantirfoundry.com).")
        auth_mode = os.environ.get("FOUNDRY_AUTH_MODE", "oauth_confidential").strip().lower()
        return cls(
            hostname=hostname.replace("https://", "").rstrip("/"),
            ontology_api_name=os.environ.get("FOUNDRY_ONTOLOGY_API_NAME", "flash-venture-ontology").strip(),
            auth_mode=auth_mode,
            client_id=os.environ.get("FOUNDRY_CLIENT_ID"),
            client_secret=os.environ.get("FOUNDRY_CLIENT_SECRET"),
            user_token=os.environ.get("FOUNDRY_USER_TOKEN"),
            flash_mcp_url=os.environ.get("FLASH_MCP_URL", DEFAULT_FLASH_MCP_URL).strip(),
        )


class FlashPalantirAIPConnector:
    """Connects Palantir Foundry Ontology objects to FLASH CAMP x RALT diagnostics."""

    def __init__(self, config: PalantirConnectorConfig) -> None:
        self.config = config
        self.client = self._build_foundry_client(config)

    @staticmethod
    def _build_foundry_client(config: PalantirConnectorConfig) -> foundry_sdk.FoundryClient:
        if config.auth_mode == "oauth_confidential":
            if not config.client_id or not config.client_secret:
                raise ValueError("FOUNDRY_CLIENT_ID and FOUNDRY_CLIENT_SECRET are required for oauth_confidential.")
            auth: foundry_sdk.Auth = foundry_sdk.ConfidentialClientAuth(
                client_id=config.client_id,
                client_secret=config.client_secret,
                hostname=config.hostname,
                scopes=config.scopes,
                should_refresh=True,
            )
        elif config.auth_mode == "user_token":
            if not config.user_token:
                raise ValueError("FOUNDRY_USER_TOKEN is required for user_token mode.")
            auth = foundry_sdk.UserTokenAuth(token=config.user_token)
        else:
            raise ValueError(f"Unsupported FOUNDRY_AUTH_MODE: {config.auth_mode}")

        return foundry_sdk.FoundryClient(auth=auth, hostname=config.hostname)

    # ------------------------------------------------------------------
    # Palantir Foundry Ontology v2 Operations (OSDK / Platform SDK)
    # ------------------------------------------------------------------
    def get_ontology_metadata(self) -> Any:
        """Fetch Ontology definition (GET /api/v2/ontologies/{ontology})."""
        return self.client.ontologies.Ontology.get(ontology=self.config.ontology_api_name)

    def list_portfolio_companies(self, object_type: str = "PortfolioCompany", page_size: int = 50) -> List[Any]:
        """List PortfolioCompany objects from the Foundry Ontology."""
        iterator = self.client.ontologies.OntologyObject.list(
            ontology=self.config.ontology_api_name,
            object_type=object_type,
            page_size=page_size,
        )
        return list(iterator)

    def apply_survival_diagnostic_action(
        self,
        action_type: str,
        company_rid_or_id: str,
        diagnostic_payload: Dict[str, Any],
    ) -> Any:
        """Write deterministic CAMP x RALT scores back via a governed Foundry Ontology Action."""
        params = {
            "company_id": company_rid_or_id,
            "survival_12m_prob": diagnostic_payload.get("survival_12m_prob"),
            "zero_cash_months": diagnostic_payload.get("zero_cash_months"),
            "burn_multiple": diagnostic_payload.get("burn_multiple"),
            "camp_ralt_summary_json": json.dumps(diagnostic_payload),
            "source_engine": USER_AGENT,
        }
        return self.client.ontologies.Action.apply(
            ontology=self.config.ontology_api_name,
            action_type=action_type,
            parameters=params,
        )

    # ------------------------------------------------------------------
    # Live FLASH Intelligence Streamable HTTP MCP Client
    # ------------------------------------------------------------------
    def _mcp_rpc(self, method: str, params: Optional[Dict[str, Any]] = None, req_id: int = 1) -> Dict[str, Any]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": USER_AGENT,
        }
        body = {"jsonrpc": "2.0", "id": req_id, "method": method, "params": params or {}}
        resp = requests.post(self.config.flash_mcp_url, headers=headers, json=body, timeout=20)
        resp.raise_for_status()
        ct = resp.headers.get("content-type", "")
        if "text/event-stream" in ct:
            for line in resp.text.splitlines():
                if line.startswith("data:"):
                    raw = line[5:].strip()
                    if raw:
                        return json.loads(raw)
        return resp.json()

    def list_flash_mcp_tools(self) -> List[Dict[str, Any]]:
        """Enumerate live deterministic scoring tools from https://api.flash.zone/mcp."""
        res = self._mcp_rpc("tools/list")
        return res.get("result", {}).get("tools", [])

    def invoke_flash_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Call a live FLASH MCP scoring tool for Foundry AIP Logic / Data Connection enrichment."""
        return self._mcp_rpc("tools/call", {"name": tool_name, "arguments": arguments}, req_id=2)

    # ------------------------------------------------------------------
    # Foundry Data Connection Webhook / OMCP Payload Builder
    # ------------------------------------------------------------------
    @staticmethod
    def build_webhook_action_request(company_id: str, cash_usd: float, monthly_burn_usd: float, monthly_revenue_usd: float) -> Dict[str, Any]:
        """Format a deterministic JSON-RPC 2.0 body suitable for a Foundry Data Connection Webhook."""
        return {
            "jsonrpc": "2.0",
            "id": f"foundry-{company_id}",
            "method": "tools/call",
            "params": {
                "name": "simulate_runway_survival",
                "arguments": {
                    "cash_usd": cash_usd,
                    "monthly_burn_usd": monthly_burn_usd,
                    "monthly_revenue_usd": monthly_revenue_usd,
                },
            },
        }
