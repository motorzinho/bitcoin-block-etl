# bitcoin-block-etl

A simple Python project that reads blocks from a Bitcoin Core node and, in the
end, loads them into SQL tables for analysis and answering questions. It is a learning project built
on a local regtest network.

## Status

Early work in progress. Right now the repository only contains the RPC layer:
a thin wrapper around `bitcoin-cli` and an exact BTC-to-satoshi conversion.
Parsing blocks into tables and the SQL analyses are planned (see Roadmap).

## Requirements

- Python 3.9 or newer
- Bitcoin Core (tested with 31.1 on macOS). Download the command-line
  binaries from <https://bitcoincore.org>.
- `pytest` to run the tests

## Set up a local regtest node

```bash
export BITCOIN_DATADIR="$HOME/btc-regtest"
bitcoind -regtest -datadir="$BITCOIN_DATADIR" -daemon

bitcoin-cli -regtest -datadir="$BITCOIN_DATADIR" createwallet demo
ADDR=$(bitcoin-cli -regtest -datadir="$BITCOIN_DATADIR" getnewaddress)
bitcoin-cli -regtest -datadir="$BITCOIN_DATADIR" generatetoaddress 101 "$ADDR"
```

Mining 101 blocks matters: a coinbase reward can only be spent after it is
100 blocks deep, so this gives the wallet a spendable balance.

## Usage

```bash
PYTHONPATH=src python3 -c "
from bitcoin_block_etl.rpc import get_block, value_to_sats
block = get_block(1)
print(block['height'], block['tx'][0]['txid'])
print(value_to_sats(block['tx'][0]['vout'][0]['value']))
"
```

On a fresh regtest chain, this prints the block height, the coinbase txid and
`5000000000` (50 BTC in satoshis).

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `BITCOIN_CLI` | `bitcoin-cli` | Path to the `bitcoin-cli` executable |
| `BITCOIN_DATADIR` | unset | Data directory of the node to talk to |
| `BITCOIN_CHAIN` | `regtest` | Network passed to `-chain` |

If `BITCOIN_DATADIR` is not set, `bitcoin-cli` falls back to its default data
directory, which may be a different node than the one you expect.

## Design notes

- Amounts are parsed as `Decimal` (never `float`) and converted to integer
  satoshis. `value_to_sats` raises an error instead of silently rounding.
- Errors from `bitcoin-cli` are raised as `BitcoinCliError` and keep the
  original message from Bitcoin Core.

## Tests

```bash
pip install pytest
pytest
```

## Limitations

- Needs a running Bitcoin Core node.
- Each block lookup spawns two `bitcoin-cli` processes, which is fine for
  regtest but slow for large ranges.
- Verbosity 3 may not work on pruned nodes, since it needs undo data.
- Only tested on regtest with Bitcoin Core 31.1.

## Roadmap

- [ ] `parse_block`: turn a block into rows for `blocks`, `transactions` and
      `outputs`
- [ ] Tests with fixture blocks, including a check that the coinbase output
      equals subsidy plus the block's fees
- [ ] Load into DuckDB or SQLite
- [ ] A few SQL analyses (fee rates, script types, block weight)
- [ ] CI with GitHub Actions

## How this was built

I built this project to learn Bitcoin internals and to practice contributing
in public. I used an AI assistant (Claude, in chat) throughout, so this section
says exactly where it helped.

| Part | Who wrote it | How I checked it |
|---|---|---|
| First versions of `get_block` and `value_to_sats` | Me, following hints from Claude (use `subprocess` with a list of arguments, parse amounts as `Decimal`) | Ran against my local regtest node |
| `_cli` helper, `BitcoinCliError`, environment-variable config, decimal validation in `value_to_sats` | Code suggested by Claude during review; I adapted and integrated it | Tested success and error cases by hand (missing node, block height out of range) |
| Unit tests | Suggested by Claude and adapted by me | `pytest` |
| Project layout and roadmap | Suggested by Claude | n/a |
| This README | First draft by Claude; I edited it (and ran every command in it) | Followed the setup steps on a fresh regtest datadir |

Claude also explained Bitcoin concepts (blocks, coinbase maturity, fees) and
helped me diagnose errors I hit locally, such as pointing `bitcoin-cli` at the
wrong data directory. I ran every command and every fix myself. [I also used
<other tool> for <what>.]

My rule for this repository: I only commit code I can explain line by line.
When a pull request includes AI-suggested code, its description says so.

## License

MIT
