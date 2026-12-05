"""
Production HTTP Server & Broker API Bridge for the Smart Portfolio Rebalancer.

Features:
- Configurable host, port, CORS, and auth token via environment variables or CLI args.
- Liveness (/api/health) and readiness (/api/ready) probes for container orchestrators.
- Security headers (X-Content-Type-Options, X-Frame-Options, Referrer-Policy).
- Strict JSON & order schema validation, body size limit (DoS protection), and path traversal guard.
- Structured rotating file + console logging and graceful SIGTERM/SIGINT shutdown.
"""

import argparse
import hmac
import json
import os
import signal
import sys
import time
import webbrowser
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from config.settings import (
    API_AUTH_TOKEN,
    APP_ENV,
    AUTO_OPEN_BROWSER,
    CORS_ALLOWED_ORIGINS,
    DASHBOARD_DIR,
    MAX_REQUEST_BODY_BYTES,
    MODELS_DIR,
    RECEIPT_FILE_PATH,
    SERVER_HOST,
    SERVER_PORT,
)
from src.deployment.broker_gateway import BrokerExecutionGateway
from src.deployment.live_activity_feed import LiveRebalanceActivityFeed
from src.utils.logger import get_logger

APP_VERSION = "2.0.0"
logger = get_logger("smart_portfolio.server")


def validate_orders_payload(orders: Any) -> Tuple[bool, str, List[Dict[str, Any]]]:
    """
    Validates and normalizes the `orders` array sent to POST /api/alpaca/execute.
    Returns (is_valid, error_message, normalized_orders).
    """
    if not isinstance(orders, list) or len(orders) == 0:
        return False, "'orders' must be a non-empty list.", []

    if len(orders) > 100:
        return False, "Order batch exceeds maximum limit of 100 orders.", []

    normalized: List[Dict[str, Any]] = []
    for idx, order in enumerate(orders):
        if not isinstance(order, dict):
            return False, f"Order at index {idx} must be a JSON object.", []

        asset = str(order.get("asset", "")).strip().upper()
        if not asset or len(asset) > 12 or not asset.replace("-", "").isalnum():
            return False, f"Order at index {idx} has an invalid 'asset' symbol.", []

        action = str(order.get("action", "")).strip().upper()
        if action not in {"BUY", "SELL"}:
            return False, f"Order at index {idx} must have 'action' equal to BUY or SELL.", []

        try:
            qty = float(order.get("qty", 0))
            estimated_price = float(order.get("estimated_price", 0))
        except (TypeError, ValueError):
            return False, f"Order at index {idx} has non-numeric 'qty' or 'estimated_price'.", []

        if qty <= 0 or estimated_price <= 0:
            return False, f"Order at index {idx} must have positive 'qty' and 'estimated_price'.", []

        alpaca_sym = str(order.get("alpaca_symbol") or asset).strip().upper()
        asset_type = str(order.get("asset_type") or ("CRYPTO" if "/USD" in alpaca_sym else "EQUITY")).strip().upper()
        if asset_type not in {"CRYPTO", "EQUITY"}:
            asset_type = "EQUITY"
        tif = str(order.get("time_in_force") or ("gtc" if asset_type == "CRYPTO" else "day")).strip().lower()

        normalized.append({
            "asset": asset,
            "alpaca_symbol": alpaca_sym,
            "asset_type": asset_type,
            "time_in_force": tif,
            "action": action,
            "qty": qty,
            "estimated_price": estimated_price,
        })

    return True, "", normalized


class ProductionDashboardServer(ThreadingHTTPServer):
    """ThreadingHTTPServer carrying runtime configuration and startup timestamp."""

    allow_reuse_address = True
    daemon_threads = True

    def __init__(
        self,
        server_address: Tuple[str, int],
        handler_cls,
        dashboard_dir: Path = DASHBOARD_DIR,
        receipt_file: Path = RECEIPT_FILE_PATH,
        models_dir: Path = MODELS_DIR,
        api_auth_token: str = API_AUTH_TOKEN,
        cors_origin: str = CORS_ALLOWED_ORIGINS,
        max_body_bytes: int = MAX_REQUEST_BODY_BYTES,
        app_env: str = APP_ENV,
    ):
        self.dashboard_dir = Path(dashboard_dir)
        self.receipt_file = Path(receipt_file)
        self.models_dir = Path(models_dir)
        self.api_auth_token = api_auth_token
        self.cors_origin = cors_origin
        self.max_body_bytes = max_body_bytes
        self.app_env = app_env
        self.started_at = time.monotonic()
        self.live_activity_feed = LiveRebalanceActivityFeed(cache_ttl_seconds=60)
        super().__init__(server_address, handler_cls)


class DashboardHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        dashboard_dir = str(getattr(args[2], "dashboard_dir", DASHBOARD_DIR)) if len(args) >= 3 else str(DASHBOARD_DIR)
        super().__init__(*args, directory=dashboard_dir, **kwargs)

    def log_message(self, format, *args):
        logger.info("%s - %s", self.address_string(), format % args)

    def end_headers(self):
        # Cache control for live financial data
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")

        # Security headers
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("X-XSS-Protection", "1; mode=block")

        # CORS headers
        cors_origin = getattr(self.server, "cors_origin", "*")
        self.send_header("Access-Control-Allow-Origin", cors_origin)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, X-API-Key")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            pass

    def send_json(self, status_code: int, data: Dict[str, Any]) -> None:
        payload = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def _is_authorized(self) -> bool:
        expected = getattr(self.server, "api_auth_token", "")
        if not expected:
            return True

        auth_header = self.headers.get("Authorization", "")
        token = ""
        if auth_header.startswith("Bearer "):
            token = auth_header[7:].strip()
        elif self.headers.get("X-API-Key"):
            token = self.headers.get("X-API-Key", "").strip()

        return bool(token) and hmac.compare_digest(token, expected)

    def _is_safe_path(self, raw_path: str) -> bool:
        parsed = urlparse(raw_path).path
        segments = [seg for seg in parsed.split("/") if seg]
        for seg in segments:
            if seg == ".." or seg.startswith("."):
                return False
        return True

    def _check_readiness(self) -> Tuple[bool, Dict[str, bool]]:
        dashboard_dir: Path = self.server.dashboard_dir
        models_dir: Path = self.server.models_dir
        checks = {
            "dashboard_index": (dashboard_dir / "index.html").is_file(),
            "dashboard_data": (dashboard_dir / "dashboard_data.json").is_file(),
            "models_directory": models_dir.is_dir(),
        }
        return all(checks.values()), checks

    def do_GET(self):
        path = urlparse(self.path).path

        if not self._is_safe_path(self.path):
            self.send_json(403, {"error": "Forbidden path"})
            return

        if path == "/api/health":
            uptime = round(time.monotonic() - getattr(self.server, "started_at", time.monotonic()), 2)
            self.send_json(200, {
                "status": "ok",
                "service": "smart_portfolio_dashboard",
                "version": APP_VERSION,
                "environment": getattr(self.server, "app_env", APP_ENV),
                "uptime_seconds": uptime,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
            return

        if path == "/api/ready":
            is_ready, checks = self._check_readiness()
            self.send_json(200 if is_ready else 503, {
                "ready": is_ready,
                "checks": checks,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
            return

        if path == "/api/rebalance-log":
            query = parse_qs(urlparse(self.path).query)
            force_refresh = query.get("refresh", ["0"])[0].lower() in {"1", "true", "yes"}
            try:
                live_feed = self.server.live_activity_feed.get_live_rebalance_log(force_refresh=force_refresh)
                self.send_json(200, live_feed)
            except Exception as e:
                logger.exception("Failed fetching live rebalance activity log: %s", e)
                self.send_json(503, {"error": f"Unable to fetch live market data: {e}", "simulated": False})
            return

        if path.startswith("/api/alpaca/positions") or path.startswith("/api/alpaca/status"):
            pos_file = self.server.dashboard_dir / "alpaca_live_positions.json"
            if pos_file.exists():
                try:
                    with open(pos_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    self.send_json(200, data)
                    return
                except Exception as e:
                    logger.exception("Failed reading alpaca_live_positions.json: %s", e)
                    self.send_json(500, {"error": "Failed to read live positions state"})
                    return
            else:
                self.send_json(200, {"status": "IDLE", "positions": [], "synced": False})
                return

        super().do_GET()

    def _read_json_body(self) -> Tuple[bool, Optional[Dict[str, Any]], int, str]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return False, None, 400, "Invalid Content-Length header"

        if length < 0:
            return False, None, 400, "Invalid Content-Length header"

        max_bytes = getattr(self.server, "max_body_bytes", MAX_REQUEST_BODY_BYTES)
        if length > max_bytes:
            return False, None, 413, f"Request body exceeds maximum allowed size ({max_bytes} bytes)"

        if length == 0:
            return True, {}, 200, ""

        raw_body = self.rfile.read(length).decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw_body)
        except json.JSONDecodeError:
            return False, None, 400, "Malformed JSON payload"

        if not isinstance(payload, dict):
            return False, None, 400, "JSON payload must be an object"

        return True, payload, 200, ""

    def do_POST(self):
        path = urlparse(self.path).path

        if path not in {"/api/alpaca/sync", "/api/alpaca/execute", "/api/rebalance-log"}:
            self.send_json(404, {"error": "Endpoint not found"})
            return

        if not self._is_authorized():
            logger.warning("Unauthorized POST %s from %s", path, self.address_string())
            self.send_json(401, {"error": "Unauthorized. Provide a valid Bearer token or X-API-Key."})
            return

        ok_body, payload, err_status, err_msg = self._read_json_body()
        if not ok_body or payload is None:
            self.send_json(err_status, {"error": err_msg})
            return

        dashboard_dir = str(self.server.dashboard_dir)
        receipt_file = str(self.server.receipt_file)

        if path == "/api/rebalance-log":
            force_refresh = bool(payload.get("refresh", False))
            key = payload.get("key") or os.environ.get("APCA_API_KEY_ID")
            secret = payload.get("secret") or os.environ.get("APCA_API_SECRET_KEY")
            endpoint = payload.get("endpoint") or os.environ.get("APCA_API_BASE_URL", "https://paper-api.alpaca.markets/v2")
            try:
                live_feed = self.server.live_activity_feed.get_live_rebalance_log(
                    force_refresh=force_refresh,
                    api_key=key,
                    api_secret=secret,
                    base_url=endpoint,
                )
                self.send_json(200, live_feed)
            except Exception as e:
                logger.exception("Failed fetching live rebalance activity log (POST): %s", e)
                self.send_json(503, {"error": f"Unable to fetch live market data: {e}", "simulated": False})
            return

        if path == "/api/alpaca/sync":
            key = payload.get("key") or os.environ.get("APCA_API_KEY_ID")
            secret = payload.get("secret") or os.environ.get("APCA_API_SECRET_KEY")
            endpoint = payload.get("endpoint") or os.environ.get("APCA_API_BASE_URL", "https://paper-api.alpaca.markets/v2")

            gateway = None
            acc_data = None
            pos_list = None
            receipt_data = None

            if key and secret:
                gateway = BrokerExecutionGateway(mode="ALPACA_PAPER", api_key=key, api_secret=secret, base_url=endpoint)
                acc_ok, acc_data = gateway.check_alpaca_account()
                if acc_ok:
                    _, pos_list = gateway.get_alpaca_positions_detailed()

            if not acc_data and os.path.exists(receipt_file):
                try:
                    with open(receipt_file, "r", encoding="utf-8") as f:
                        receipt_data = json.load(f)
                except Exception as e:
                    logger.warning("Could not load existing receipt file %s: %s", receipt_file, e)

            if not gateway:
                gateway = BrokerExecutionGateway(mode="SIMULATED_PAPER")

            sync_ok = gateway.sync_to_dashboard(
                dashboard_dir=dashboard_dir,
                account_data=acc_data,
                positions_list=pos_list,
                receipt=receipt_data,
            )

            pos_file = os.path.join(dashboard_dir, "alpaca_live_positions.json")
            resp_data: Dict[str, Any] = {"success": sync_ok}
            if os.path.exists(pos_file):
                try:
                    with open(pos_file, "r", encoding="utf-8") as f:
                        resp_data.update(json.load(f))
                except Exception as e:
                    logger.warning("Failed reading updated positions file: %s", e)
            self.send_json(200, resp_data)
            return

        if path == "/api/alpaca/execute":
            valid_orders, val_err, normalized_orders = validate_orders_payload(payload.get("orders"))
            if not valid_orders:
                self.send_json(400, {"error": val_err})
                return

            key = payload.get("key") or os.environ.get("APCA_API_KEY_ID")
            secret = payload.get("secret") or os.environ.get("APCA_API_SECRET_KEY")
            endpoint = payload.get("endpoint") or os.environ.get("APCA_API_BASE_URL", "https://paper-api.alpaca.markets/v2")
            regime_ctx = str(payload.get("regime", "Bull Market"))[:64]

            mode = "ALPACA_PAPER" if (key and secret) else "SIMULATED_PAPER"
            gateway = BrokerExecutionGateway(mode=mode, api_key=key, api_secret=secret, base_url=endpoint)

            receipt = gateway.execute_orders(normalized_orders, regime_context=regime_ctx)
            gateway.export_receipt_json(receipt, receipt_file)

            acc_data = None
            pos_list = None
            if key and secret:
                _, acc_data = gateway.check_alpaca_account()
                _, pos_list = gateway.get_alpaca_positions_detailed()

            gateway.sync_to_dashboard(
                dashboard_dir=dashboard_dir,
                account_data=acc_data,
                positions_list=pos_list,
                receipt=receipt,
            )

            self.server.live_activity_feed.invalidate_cache()
            self.send_json(200, {"success": True, "receipt": receipt})
            return


def create_server(
    host: str = SERVER_HOST,
    port: int = SERVER_PORT,
    dashboard_dir: Path = DASHBOARD_DIR,
    receipt_file: Path = RECEIPT_FILE_PATH,
    models_dir: Path = MODELS_DIR,
    api_auth_token: str = API_AUTH_TOKEN,
    cors_origin: str = CORS_ALLOWED_ORIGINS,
    max_body_bytes: int = MAX_REQUEST_BODY_BYTES,
    app_env: str = APP_ENV,
) -> ProductionDashboardServer:
    """Factory function to create a configured dashboard HTTP server."""
    return ProductionDashboardServer(
        (host, port),
        DashboardHandler,
        dashboard_dir=dashboard_dir,
        receipt_file=receipt_file,
        models_dir=models_dir,
        api_auth_token=api_auth_token,
        cors_origin=cors_origin,
        max_body_bytes=max_body_bytes,
        app_env=app_env,
    )


def run_dashboard_server(
    host: str = SERVER_HOST,
    port: int = SERVER_PORT,
    open_browser: bool = AUTO_OPEN_BROWSER,
    app_env: str = APP_ENV,
) -> None:
    server = create_server(host=host, port=port, app_env=app_env)
    display_host = "localhost" if host in ("0.0.0.0", "") else host
    url = f"http://{display_host}:{port}"

    logger.info("===========================================================================")
    logger.info("  AI SMART PORTFOLIO REBALANCING SYSTEM v%s (%s)", APP_VERSION, app_env.upper())
    logger.info("===========================================================================")
    logger.info("Dashboard Directory : %s", DASHBOARD_DIR)
    logger.info("Receipt File Path   : %s", RECEIPT_FILE_PATH)
    logger.info("Serving Address     : http://%s:%d", host, port)
    logger.info("Auth Protection     : %s", "ENABLED" if API_AUTH_TOKEN else "DISABLED (local/demo)")
    logger.info("Health Endpoints    : /api/health, /api/ready")

    def _handle_shutdown(signum, _frame):
        logger.info("Received signal %s — shutting down gracefully...", signum)
        server.shutdown()

    signal.signal(signal.SIGINT, _handle_shutdown)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_shutdown)

    if open_browser:
        try:
            webbrowser.open(url)
            logger.info("Opened browser at %s", url)
        except Exception as e:
            logger.warning("Could not auto-open browser (%s). Open %s manually.", e, url)

    try:
        server.serve_forever()
    finally:
        server.server_close()
        logger.info("Dashboard server stopped cleanly.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smart Portfolio Rebalancer Production Server")
    parser.add_argument("--host", default=SERVER_HOST, help="Bind host (default from HOST env)")
    parser.add_argument("--port", type=int, default=SERVER_PORT, help="Bind port (default from PORT env)")
    parser.add_argument("--no-browser", action="store_true", help="Disable automatic browser launch")
    parser.add_argument("--env", default=APP_ENV, choices=["development", "production"], help="Runtime environment")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    should_open = AUTO_OPEN_BROWSER and not args.no_browser and args.env != "production"
    run_dashboard_server(host=args.host, port=args.port, open_browser=should_open, app_env=args.env)
