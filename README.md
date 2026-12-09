# Hippo data project

Python 3.10, standard library only. Nothing to install.

## How to run

```bash
python3 main.py --pharmacies pharmacies --claims claims --reverts reverts --top-quantities 5
```

`--pharmacies`, `--claims` and `--reverts` accept one or more directories.

Optional:
- `--include-reverted`: include reverted claims in the prices (goals 2 and 3)
- `--top-quantities N`: how many quantities to show per drug (goal 4). Without it, all are shown

The results are written to `output/`:
- `metrics.json` (goal 2)
- `top_chains.json` (goal 3)
- `most_prescribed_quantities.json` (goal 4)

## Tests

```bash
python3 -m unittest discover
```

## Decisions

- Events with missing fields, wrong types, invalid dates, negative prices or quantity not greater than zero are ignored, and so are claims from pharmacies outside the dataset.
- Reverted claims count as fills, but not in the prices, since the sale did not happen.
- `avg_price` is the simple average of the unit price (`price / quantity`) of each claim.
- Reverted claims count in the most common quantities, because the drug was still prescribed.
- Three claims have two reverts each. They are counted once.
