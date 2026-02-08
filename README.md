# 🎰 Vortex Roulette Verifier

A provable fairness verifier for roulette games using **Provable Fairness** technology.

## 📋 Description

This script allows you to verify the fairness of roulette round results. It uses a cryptographic method that guarantees the result was not tampered with after players placed their bets.

### How does it work?

1. **Before the round**: A SHA-256 hash of a random seed (64-character hex string) is published
2. **During the round**: Players place their bets
3. **After the round**: The seed is revealed, and the script verifies:
   - Whether the seed matches the published hash
   - Whether the winner was calculated correctly based on the seed and bets

## 🚀 Installation

The script is written in Python 3 and requires no additional dependencies (uses only the standard library).

```bash
# Clone the repository
git clone https://github.com/yourusername/vortex-roulette-verify.git
cd vortex-roulette-verify
```

## 💻 Usage

### Basic syntax

```bash
python verify_roulette.py --seed <seed> --hash <hash> --bets <bets.json>
```

### Parameters

| Parameter | Description                                          | Example           |
| --------- | ---------------------------------------------------- | ----------------- |
| `--seed`  | 64-character hex string revealed after the round     | `a1b2c3d4e5f6...` |
| `--hash`  | 64-character SHA-256 hash published before the round | `f1e2d3c4b5a6...` |
| `--bets`  | Path to JSON file with player bets                   | `bets.json`       |

### Usage example

```bash
python verify_roulette.py \
  --seed a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890 \
  --hash f1e2d3c4b5a6789012345678901234567890123456789012345678901234567890 \
  --bets bets.json
```

## 📄 bets.json file format

The script supports three JSON file formats for bets:

### Format 1: Simple object

```json
{
  "123456": 1.23,
  "789012": 5.5,
  "345678": 2.0
}
```

### Format 2: Object with additional information

```json
{
  "123456": {
    "amount": 1.23,
    "username": "alice"
  },
  "789012": {
    "amount": 5.5,
    "username": "bob"
  }
}
```

### Format 3: Array of objects

```json
[
  {
    "telegram_id": "123456",
    "amount": 1.23,
    "username": "alice"
  },
  {
    "telegram_id": "789012",
    "amount": 5.5,
    "username": "bob"
  }
]
```

> **Note**:
>
> - `telegram_id` — required field (player identifier)
> - `amount` — required field (bet amount, must be a positive number)
> - `username` — optional field (username for display)

## ✅ Example output

On successful verification, the script will output:

```
✅  Round verified as provably fair!

Verification details:
Hash   : f1e2d3c4b5a6789012345678901234567890123456789012345678901234567890
Seed   : a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890
Bets   : bets.json (3 players, total: 8.73)
Random : 4.56 (range 0.00…8.73)

🏆  Winner:
Telegram ID: 789012
Username   : @bob
Amount     : 5.50
```

## ⚠️ Error handling

The script automatically checks:

- ✅ Seed format correctness (64 hex characters)
- ✅ Hash format correctness (64 hex characters)
- ✅ Seed matches the published hash
- ✅ Validity of the JSON file with bets
- ✅ Presence of required fields in bets
- ✅ Positivity of bet amounts

If an error is detected, the script will output an appropriate message and exit.

## 🔒 Security

- The script uses the cryptographically secure SHA-256 algorithm
- The result is fully deterministic: identical input data always produces the same result
- It's impossible to tamper with the result after the hash is published

---

**Made with ❤️ for ensuring game fairness**
