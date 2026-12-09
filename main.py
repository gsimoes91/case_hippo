import argparse
import json
import logging
from pathlib import Path

from hippo.metrics import calculate_metrics, most_prescribed_quantities, top_chains
from hippo.reader import load_claims, load_pharmacies, load_reverts


def write_json(path, data):
    """Write the data to a JSON file."""
    path.write_text(json.dumps(data, indent=4))
    logging.info("%s written", path)


def main():
    """Read the input folders, calculate the metrics and write the results."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--pharmacies", nargs="+", required=True)
    parser.add_argument("--claims", nargs="+", required=True)
    parser.add_argument("--reverts", nargs="+", required=True)
    parser.add_argument("--include-reverted", action="store_true", help="include reverted claims in the prices")
    parser.add_argument("--top-quantities", type=int, help="quantities per drug (default: all)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    pharmacies = load_pharmacies(args.pharmacies)
    reverted_ids = load_reverts(args.reverts)
    claims = load_claims(args.claims, pharmacies, reverted_ids)

    output = Path("output")
    output.mkdir(exist_ok=True)
    write_json(output / "metrics.json", calculate_metrics(claims, args.include_reverted))
    write_json(output / "top_chains.json", top_chains(claims, args.include_reverted))
    write_json(output / "most_prescribed_quantities.json", most_prescribed_quantities(claims, args.top_quantities))


if __name__ == "__main__":
    main()
