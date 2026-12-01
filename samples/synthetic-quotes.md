# Synthetic quote fixture

`synthetic_usdchf_m1.csv` is generated entirely by
[`generate_synthetic_quotes.py`](generate_synthetic_quotes.py), with no inputs,
network requests, market data, or account records. The USDCHF symbol and UTC
dates are labels for the examples, not a claim that these prices traded.

The fixture spans March 15 through April 15, 2021 (inclusive). It includes
weekend breaks, short intra-session gaps, a variable bid/ask spread, volume,
and deliberately rising and falling quotes to exercise both sides of pending
orders. The scenario example injects its own price and spread events.

Regenerate the exact file from the repository root:

```bash
python samples/generate_synthetic_quotes.py
```
