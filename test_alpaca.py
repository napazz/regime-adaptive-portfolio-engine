"""
Quick Test Utility for Alpaca Paper Trading API v2.
Usage:
    python test_alpaca.py --key YOUR_KEY_ID --secret YOUR_SECRET_KEY
or set environment variables:
    set APCA_API_KEY_ID=YOUR_KEY_ID
    set APCA_API_SECRET_KEY=YOUR_SECRET_KEY
    python test_alpaca.py
"""

import sys
import os
import argparse

# Force UTF-8 on Windows console if supported
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Add project root to sys.path
PROJECT_DIR = r"C:\Users\A15\.gemini\antigravity\scratch\smart_portfolio_rebalancer"
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from src.deployment.broker_gateway import BrokerExecutionGateway


def main():
    parser = argparse.ArgumentParser(description="Test Alpaca Paper Trading API v2 Connection")
    parser.add_argument("--key", help="Alpaca API Key ID (starts with PK...)")
    parser.add_argument("--secret", help="Alpaca Secret Key")
    parser.add_argument("--endpoint", default="https://paper-api.alpaca.markets/v2", help="Alpaca Base Endpoint")
    parser.add_argument("--execute", action="store_true", default=True, help="Execute orders to Alpaca")
    args = parser.parse_args()

    key = args.key or os.environ.get("APCA_API_KEY_ID")
    secret = args.secret or os.environ.get("APCA_API_SECRET_KEY")

    print("=" * 70)
    print("  ALPACA PAPER TRADING API v2 - LIVE REBALANCE SYNCHRONIZATION")
    print("=" * 70)
    print(f"[*] Target Endpoint: {args.endpoint}")

    total_value = 100000.00
    current_holdings = {}

    if not key or not secret:
        print("[!] No API Key / Secret provided via arguments.")
        print("    You can run: python test_alpaca.py --key <PK...> --secret <sk...>")
        print("    Running in Simulated Paper Gateway mode...\n")
        gateway = BrokerExecutionGateway(mode="SIMULATED_PAPER")
    else:
        print(f"[*] Using Key ID: {key[:6]}******")
        gateway = BrokerExecutionGateway(mode="ALPACA_PAPER", api_key=key, api_secret=secret, base_url=args.endpoint)
        print("[*] Checking live account balance (GET /v2/account)...")
        success, acc = gateway.check_alpaca_account()
        if success:
            print("=" * 70)
            print("  [OK] ALPACA PAPER TRADING CONNECTION VERIFIED!")
            print("=" * 70)
            print(f"  Account Status:   {acc.get('status')}")
            print(f"  Currency:         {acc.get('currency')}")
            print(f"  Cash Balance:     ${acc.get('cash'):,.2f}")
            print(f"  Portfolio Value:  ${acc.get('portfolio_value'):,.2f}")
            print(f"  Buying Power:     ${acc.get('buying_power'):,.2f}")
            total_value = acc.get("portfolio_value", 100000.0) or 100000.0
            if total_value < 1000.0:
                total_value = acc.get("cash", 100000.0) or 100000.0

            # Fetch live positions from Alpaca to see what we actually own!
            print("\n[*] Fetching live positions (GET /v2/positions)...")
            pos_ok, live_pos = gateway.get_alpaca_positions()
            if pos_ok and live_pos:
                print(f"[+] Found {len(live_pos)} existing open positions:")
                for s, val in live_pos.items():
                    print(f"    - {s}: ${val:,.2f}")
                current_holdings = live_pos
            else:
                print("[+] No existing open positions found (Fresh Cash Account: 100% Cash).")
                current_holdings = {}
            print("=" * 70)
        else:
            print(f"[ERROR] Failed to connect to Alpaca: {acc.get('error')}")
            return

    # Sizing orders based on target allocation
    print("\n[*] Sizing Portfolio Target Allocation (Regime-Adaptive Target):")
    print("    - SPY (US 500 Index):   35.0%")
    print("    - GLD (Gold Trust):     15.0%")
    print("    - NVDA (AI Leader):     10.0%")
    print("    - BTC (Digital Store):  20.0%")
    print("    - Cash Buffer:          20.0%")

    target_weights = {"SPY": 0.35, "GLD": 0.15, "NVDA": 0.10, "BTC": 0.20}
    current_prices = {"SPY": 585.0, "GLD": 240.0, "NVDA": 125.0, "BTC": 98200.0}

    orders = gateway.calculate_rebalance_orders(
        current_holdings=current_holdings,
        target_weights=target_weights,
        current_prices=current_prices,
        total_portfolio_value=total_value
    )

    if not orders:
        print("[+] Portfolio is already within optimal tolerance boundaries! No orders needed.")
        return

    print(f"\n[+] Generated {len(orders)} executable rebalancing orders:")
    for o in orders:
        print(f"    - [{o['action']}] {o['qty']} {o['alpaca_symbol']} (~${o['estimated_value']:,.2f} | Est Fee: ${o['estimated_fee']:.2f})")

    print("\n[*] Dispatching batch orders to Alpaca Gateway...")
    receipt = gateway.execute_orders(orders, regime_context="Bull Market")

    receipt_file = "alpaca_execution_receipt.json"
    gateway.export_receipt_json(receipt, receipt_file)

    print("\n" + "=" * 70)
    print("  BATCH EXECUTION SUMMARY")
    print("=" * 70)
    for fill in receipt["executed_orders"]:
        status_tag = "[FILLED]" if ("ACCEPTED" in fill["status"] or "FILLED" in fill["status"]) else "[FAILED]"
        print(f"  {status_tag} {fill['side']} {fill['ordered_qty']} {fill['alpaca_symbol']} -> Status: {fill['status']} (Venue: {fill['broker_venue']})")
    print("=" * 70)
    print(f"[+] Audit receipt saved to: {receipt_file}")


if __name__ == "__main__":
    main()
