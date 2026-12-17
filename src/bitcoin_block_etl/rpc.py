"""Helpers  to reading blocks from a bitcoin-core node ."""

import json
import subprocess
from decimal import Decimal
import os

BITCOIN_CLI = os.environ.get("BITCOIN_CLI", "bitcoin-cli")
BITCOIN_DATADIR = os.environ.get("BITCOIN_DATADIR")
BITCOIN_CHAIN = os.environ.get("BITCOIN_CHAIN", "regtest")
SATS_PER_BTC = Decimal(100_000_000)


class BitcoinCliError(RuntimeError):
    """Runtime errors when calling the bitcoin-cli."""

def _cli(*args: str) -> str:
    cmd = [BITCOIN_CLI, f"-chain={BITCOIN_CHAIN}"]
    if BITCOIN_DATADIR:
        cmd.append(f"-datadir={BITCOIN_DATADIR}")
    cmd.extend(args)
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise BitcoinCliError(f"{BITCOIN_CLI!r} não encontrado") from exc
    except subprocess.CalledProcessError as exc:
        raise BitcoinCliError(exc.stderr.strip()) from exc
    return result.stdout.strip()

def get_block(height: int, verbosity: int = 3) -> dict:
    """Returns the block at the specified height as a Python dictionary."""
    block_hash = _cli("getblockhash", str(height))
    block_json = _cli("getblock", block_hash, str(verbosity))
    return json.loads(block_json, parse_float=Decimal)


def value_to_sats(value: Decimal) -> int:
    """Converts any amount in BTC to an integer number of satoshis."""
    sats = value * SATS_PER_BTC
    if sats != sats.to_integral_value():
        raise ValueError(f"{value} BTC has more than 8 decimal places")
    return int(sats)
