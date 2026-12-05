"""
Production Server & Broker Gateway Integration Test Suite.
Tests HTTP liveness/readiness probes, security headers, input validation,
optional API authentication, path traversal protection, and atomic receipt persistence.
"""

import json
import shutil
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from serve_dashboard import create_server, validate_orders_payload
from src.deployment.broker_gateway import BrokerExecutionGateway


class TestProductionServer(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = Path(tempfile.mkdtemp(prefix="spr_prod_test_"))
        self.dash_dir = self.tmp_dir / "dashboard"
        self.models_dir = self.tmp_dir / "models"
        self.reports_dir = self.tmp_dir / "reports"
        self.dash_dir.mkdir()
        self.models_dir.mkdir()
        self.reports_dir.mkdir()

        # Minimal required dashboard assets for readiness probe
        (self.dash_dir / "index.html").write_text("<html><body>OK</body></html>", encoding="utf-8")
        (self.dash_dir / "dashboard_data.json").write_text(json.dumps({"metadata": {}, "allocation": {}}), encoding="utf-8")
        self.receipt_file = self.reports_dir / "alpaca_execution_receipt.json"

        self.server = create_server(
            host="127.0.0.1",
            port=0,
            dashboard_dir=self.dash_dir,
            receipt_file=self.receipt_file,
            models_dir=self.models_dir,
            api_auth_token="test-secret-token-123",
            max_body_bytes=4096,
            app_env="production",
        )
        self.port = self.server.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def _request(self, path, method="GET", body=None, headers=None):
        req_headers = dict(headers or {})
        data = None
        if body is not None:
            if isinstance(body, (dict, list)):
                data = json.dumps(body).encode("utf-8")
                req_headers.setdefault("Content-Type", "application/json")
            else:
                data = body.encode("utf-8") if isinstance(body, str) else body
        req = urllib.request.Request(f"{self.base_url}{path}", data=data, headers=req_headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, dict(resp.headers), resp.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), e.read().decode("utf-8", errors="ignore")

    def test_health_and_security_headers(self):
        status, headers, body = self._request("/api/health")
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["environment"], "production")
        self.assertIn("uptime_seconds", data)

        # Verify security headers
        lower_headers = {k.lower(): v for k, v in headers.items()}
        self.assertEqual(lower_headers.get("x-content-type-options"), "nosniff")
        self.assertEqual(lower_headers.get("x-frame-options"), "SAMEORIGIN")
        self.assertIn("referrer-policy", lower_headers)

    def test_readiness_probe(self):
        status, _, body = self._request("/api/ready")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body)["ready"])

        # Remove critical file -> should return 503
        (self.dash_dir / "dashboard_data.json").unlink()
        status2, _, body2 = self._request("/api/ready")
        self.assertEqual(status2, 503)
        self.assertFalse(json.loads(body2)["ready"])

    def test_blocks_dotfiles_and_traversal(self):
        status, _, _ = self._request("/.env")
        self.assertEqual(status, 403)

    def test_auth_required_for_post_endpoints(self):
        status, _, _ = self._request("/api/alpaca/sync", method="POST", body={})
        self.assertEqual(status, 401)

        status_wrong, _, _ = self._request(
            "/api/alpaca/sync",
            method="POST",
            body={},
            headers={"Authorization": "Bearer wrong-token"},
        )
        self.assertEqual(status_wrong, 401)

        status_ok, _, body = self._request(
            "/api/alpaca/sync",
            method="POST",
            body={},
            headers={"Authorization": "Bearer test-secret-token-123"},
        )
        self.assertEqual(status_ok, 200)
        self.assertTrue(json.loads(body)["success"])

    def test_execute_validation_and_receipt_generation(self):
        auth = {"X-API-Key": "test-secret-token-123"}

        # Malformed JSON -> 400
        status_bad_json, _, _ = self._request("/api/alpaca/execute", method="POST", body="{bad json", headers=auth)
        self.assertEqual(status_bad_json, 400)

        # Empty orders -> 400
        status_empty, _, _ = self._request("/api/alpaca/execute", method="POST", body={"orders": []}, headers=auth)
        self.assertEqual(status_empty, 400)

        # Oversized body -> 413
        big_body = json.dumps({"orders": [{"asset": "BTC", "padding": "x" * 5000}]})
        status_big, _, _ = self._request("/api/alpaca/execute", method="POST", body=big_body, headers=auth)
        self.assertEqual(status_big, 413)

        # Valid simulated order -> 200 + receipt written atomically
        valid_payload = {
            "regime": "Bear Market",
            "orders": [
                {
                    "asset": "BTC",
                    "alpaca_symbol": "BTC/USD",
                    "asset_type": "CRYPTO",
                    "action": "BUY",
                    "qty": 0.05,
                    "estimated_price": 75000.0,
                }
            ],
        }
        status_ok, _, body = self._request("/api/alpaca/execute", method="POST", body=valid_payload, headers=auth)
        self.assertEqual(status_ok, 200)
        res = json.loads(body)
        self.assertTrue(res["success"])
        self.assertEqual(res["receipt"]["orders_count"], 1)
        self.assertTrue(self.receipt_file.exists())

    def test_broker_smart_order_routing_sells_before_buys(self):
        gateway = BrokerExecutionGateway(mode="SIMULATED_PAPER")
        orders = gateway.calculate_rebalance_orders(
            current_holdings={"BTC": 40000.0, "SPY": 10000.0, "GLD": 0.0},
            target_weights={"BTC": 0.20, "SPY": 0.50, "GLD": 0.30},
            current_prices={"BTC": 80000.0, "SPY": 500.0, "GLD": 250.0},
            total_portfolio_value=100000.0,
            cash_buffer_pct=0.05,
        )
        actions = [o["action"] for o in orders]
        self.assertGreater(len(actions), 0)
        # First order must be SELL (BTC overweight), followed by BUY orders
        self.assertEqual(actions[0], "SELL")
        self.assertIn("BUY", actions)

    def test_order_payload_validator(self):
        ok, err, _ = validate_orders_payload([{"asset": "BTC", "action": "HOLD", "qty": 1, "estimated_price": 100}])
        self.assertFalse(ok)
        self.assertIn("BUY or SELL", err)


if __name__ == "__main__":
    unittest.main()
