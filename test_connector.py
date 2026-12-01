"""Automated verification suite for FLASH Intelligence x Palantir Foundry/AIP Connector."""

import unittest
from connector import (
    FlashPalantirAIPConnector,
    PalantirConnectorConfig,
    USER_AGENT,
)


class TestFlashPalantirAIPConnector(unittest.TestCase):
    def test_oauth_confidential_client_initialization(self):
        cfg = PalantirConnectorConfig(
            hostname="demo.palantirfoundry.com",
            auth_mode="oauth_confidential",
            client_id="flash-test-client-id",
            client_secret="flash-test-client-secret",
        )
        conn = FlashPalantirAIPConnector(cfg)
        self.assertIsNotNone(conn.client.ontologies.Ontology)
        self.assertIsNotNone(conn.client.ontologies.OntologyObject)
        self.assertIsNotNone(conn.client.ontologies.Action)

    def test_user_token_client_initialization(self):
        cfg = PalantirConnectorConfig(
            hostname="demo.palantirfoundry.com",
            auth_mode="user_token",
            user_token="demo-token-value",
        )
        conn = FlashPalantirAIPConnector(cfg)
        self.assertEqual(conn.config.ontology_api_name, "flash-venture-ontology")

    def test_webhook_payload_builder(self):
        payload = FlashPalantirAIPConnector.build_webhook_action_request(
            company_id="co-001",
            cash_usd=2_500_000,
            monthly_burn_usd=180_000,
            monthly_revenue_usd=65_000,
        )
        self.assertEqual(payload["jsonrpc"], "2.0")
        self.assertEqual(payload["params"]["name"], "simulate_runway_survival")

    def test_live_flash_mcp_tools_discovery(self):
        cfg = PalantirConnectorConfig(
            hostname="demo.palantirfoundry.com",
            auth_mode="user_token",
            user_token="demo-token-value",
        )
        conn = FlashPalantirAIPConnector(cfg)
        tools = conn.list_flash_mcp_tools()
        names = {t["name"] for t in tools}
        self.assertIn("simulate_runway_survival", names)
        self.assertIn("benchmark_burn_decile", names)
        self.assertIn("score_company_readiness", names)
        print(f"[PASS] Live FLASH MCP tools verified ({len(tools)}): {sorted(names)} | UA={USER_AGENT}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
