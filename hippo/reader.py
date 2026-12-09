import csv
import json
import logging
from datetime import datetime
from pathlib import Path

NUMBER = (int, float)
CLAIM_SCHEMA = {"id": str, "npi": str, "ndc": str, "price": NUMBER, "quantity": NUMBER, "timestamp": str}
REVERT_SCHEMA = {"id": str, "claim_id": str, "timestamp": str}


def list_files(folders, extension):
    """Return the files with the given extension from all folders."""
    return [file for folder in folders for file in sorted(Path(folder).iterdir()) if file.suffix == extension]


def load_pharmacies(folders):
    """Read the pharmacy CSV files and return a dict of npi to chain."""
    chain_by_npi = {}
    for file in list_files(folders, ".csv"):
        with file.open(newline="") as f:
            for row in csv.DictReader(f):
                chain_by_npi[row["npi"]] = row["chain"]

    logging.info("%d pharmacies", len(chain_by_npi))
    return chain_by_npi


def is_valid(record, schema):
    """Check if an event has the expected fields, types and values."""
    # missing fields or wrong types
    if not all(isinstance(record.get(field), types) for field, types in schema.items()):
        return False
    try:
        datetime.fromisoformat(record["timestamp"])
    except ValueError:
        return False
    # reverts have no price or quantity, so the defaults let them pass
    return record.get("price", 0) >= 0 and record.get("quantity", 1) > 0


def load_json(folders, schema):
    """Read the events from the JSON files and return only the valid ones."""
    records = []
    for file in list_files(folders, ".json"):
        records.extend(json.loads(file.read_text()))

    valid = [record for record in records if is_valid(record, schema)]
    logging.info("%s: %d read, %d invalid", ", ".join(folders), len(records), len(records) - len(valid))
    return valid


def load_reverts(folders):
    """Return the ids of the reverted claims, without duplicates."""
    # a set, because some claims were reverted more than once
    return {revert["claim_id"] for revert in load_json(folders, REVERT_SCHEMA)}


def load_claims(folders, chain_by_npi, reverted_ids):
    """Return claims from known pharmacies, each id once, with chain, unit_price and is_revert added."""
    claims = []
    seen_ids = set()
    repeated = 0
    for claim in load_json(folders, CLAIM_SCHEMA):
        # in a stream the same event can arrive twice, and it would count the price twice
        if claim["id"] in seen_ids:
            repeated += 1
            continue
        seen_ids.add(claim["id"])

        if claim["npi"] in chain_by_npi:
            claim["chain"] = chain_by_npi[claim["npi"]]
            claim["quantity"] = float(claim["quantity"])
            claim["unit_price"] = claim["price"] / claim["quantity"]
            claim["is_revert"] = claim["id"] in reverted_ids
            claims.append(claim)

    logging.info("%d repeated claims ignored", repeated)
    logging.info("%d claims from known pharmacies", len(claims))
    return claims
