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

## What I found in the data

- 4,085 claims (15%) come from 3 pharmacies that are not in the pharmacy dataset (`0000000000`, `2345678901` and `6789012345`). Together they add up to 53.6 million, which is not in the results.
- The 3 invalid claims have the same pharmacy, price (159,228.00) and timestamp. Two have no quantity and one has quantity zero. It looks like a problem at the source.
- 3 revert events appear twice, with the same id and different timestamps.
- 2 revert events are dated before their claim. They are still counted as reverts, but this should be checked with the source.
- There are no repeated claims in the sample, but they are ignored if they happen, so the same sale is not counted twice.

## Using the 10 cores

The sample runs in under a second, so I kept a single process and simpler code.
With more data, I would split the claim files between processes with `multiprocessing`.
Each process would return partial sums and counts, which are merged at the end
to calculate the averages.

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
