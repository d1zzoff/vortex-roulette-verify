"""verify_roulette.py – Roulette provable fairness verifier.

Usage:
    python verify_roulette.py --seed <seed> --hash <hash> --bets <bets.json>

Arguments:
    --seed   64-character hex string (revealed after the round)
    --hash   64-character SHA-256 hex string (committed before the round)
    --bets   Path to bets.json (exported after the round)

Supported bets.json formats:
    {"123456": 1.23, ...}
    {"123456": {"amount": 1.23, "username": "alice"}, ...}
    [{"telegram_id": "1089740073", "amount": 25}, ...]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

def load_bets(path: Path) -> Tuple[Dict[str, float], Dict[str, str]]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        sys.exit(f"Failed to read bets file '{path}': {exc}")

    bets: Dict[str, float] = {}
    telegram_usernames: Dict[str, str] = {}

    if isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                sys.exit("Array items must be objects with 'telegram_id' and 'amount'")
            telegram_id = item.get("telegram_id")
            amount = item.get("amount")
            username = item.get("username", "")
            if not telegram_id:
                sys.exit("Array items must have 'telegram_id'")
            if amount is None:
                sys.exit(f"Missing 'amount' for Telegram ID '{telegram_id}'")
            try:
                amt_float = float(amount)
            except Exception:
                sys.exit(f"Stake '{amount}' for Telegram ID '{telegram_id}' is not a valid number")
            if amt_float <= 0:
                sys.exit(f"Stake for Telegram ID '{telegram_id}' must be positive")
            bets[str(telegram_id)] = bets.get(str(telegram_id), 0.0) + amt_float
            if username:
                telegram_usernames[str(telegram_id)] = str(username)
    elif isinstance(raw, dict):
        for telegram_id, amount in raw.items():
            if isinstance(amount, dict):
                amt_val = amount.get("amount")
                username_val = amount.get("username") or ""
            else:
                amt_val = amount
                username_val = ""
            try:
                amt_float = float(amt_val)
            except Exception:
                sys.exit(f"Stake '{amt_val}' for Telegram ID '{telegram_id}' is not a valid number")
            if amt_float <= 0:
                sys.exit(f"Stake for Telegram ID '{telegram_id}' must be positive")
            bets[telegram_id] = bets.get(telegram_id, 0.0) + amt_float
            if username_val:
                telegram_usernames[telegram_id] = username_val
    else:
        sys.exit("bets.json must be a JSON object or array with the supported formats.")

    return bets, telegram_usernames

def create_bets_snapshot(bets: Dict[str, float]) -> str:
    snapshot_data = []
    for telegram_id in sorted(bets.keys()):
        snapshot_data.append({
            "telegram_id": telegram_id,
            "amount": str(bets[telegram_id])
        })
    return json.dumps(snapshot_data, separators=(',', ':'))

def generate_random_value(seed: str, total_value: float, bets_snapshot: str) -> float:
    combined = f"{seed}:{total_value}:{bets_snapshot}"
    hash_hex = hashlib.sha256(combined.encode('utf-8')).hexdigest()
    hash_int = int(hash_hex, 16)
    modulus = int(total_value * 100)
    if modulus == 0:
        return 0.0
    return (hash_int % modulus) / 100.0

def select_winner(bets: Dict[str, float], total_value: float, random_value: float) -> str:
    if total_value == 0:
        sys.exit("No bets in this round – nothing to verify")
    cumulative = 0.0
    for telegram_id in sorted(bets.keys()):
        cumulative += bets[telegram_id]
        if random_value <= cumulative:
            return telegram_id
    return sorted(bets.keys())[-1]

def main() -> None:
    parser = argparse.ArgumentParser(description="Verify provably fair Roulette round")
    parser.add_argument("--seed", required=True, help="64-char hex string revealed after the round")
    parser.add_argument("--hash", required=True, help="64-char hex SHA-256 published before the round")
    parser.add_argument("--bets", required=True, type=Path, help="Path to bets.json exported from the round")
    args = parser.parse_args()

    if len(args.seed) != 64:
        sys.exit("Seed must be 64 hex characters")
    try:
        seed_bytes = bytes.fromhex(args.seed)
    except ValueError:
        sys.exit("Seed is not valid hexadecimal data")
    if len(args.hash) != 64:
        sys.exit("Hash must be 64 hex characters")
    seed_hash = hashlib.sha256(seed_bytes).hexdigest()
    if seed_hash.lower() != args.hash.lower():
        sys.exit("❌  HASH mismatch – seed has been tampered with")

    bets, telegram_usernames = load_bets(args.bets)
    bets_snapshot = create_bets_snapshot(bets)
    total_value = sum(bets.values())
    calculated_random = generate_random_value(args.seed, total_value, bets_snapshot)
    winner_telegram_id = select_winner(bets, total_value, calculated_random)
    print("✅  Round verified as provably fair!")
    print("\nVerification details:")
    print(f"Hash   : {args.hash}")
    print(f"Seed   : {args.seed}")
    print(f"Bets   : {args.bets} ({len(bets)} players, total: {total_value:.2f})")
    print(f"Random : {calculated_random:.2f} (range 0.00…{total_value:.2f})")
    print("\n🏆  Winner:")
    winner_telegram_username = telegram_usernames.get(winner_telegram_id, "")
    if winner_telegram_username:
        print(f"Telegram ID: {winner_telegram_id}")
        print(f"Username   : @{winner_telegram_username}")
        print(f"Amount     : {bets[winner_telegram_id]:.2f}")
    else:
        print(f"Telegram ID: {winner_telegram_id}")
        print(f"Amount     : {bets[winner_telegram_id]:.2f}")

if __name__ == '__main__':
    main()
