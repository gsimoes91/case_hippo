from collections import Counter, defaultdict


def calculate_metrics(claims, include_reverted=False):
    """Return fills, reverts, average unit price and total price by npi and ndc."""
    groups = defaultdict(list)
    for claim in claims:
        groups[(claim["npi"], claim["ndc"])].append(claim)

    result = []
    for (npi, ndc), group in sorted(groups.items()):
        # claims used in the price metrics
        priced = [claim for claim in group if include_reverted or not claim["is_revert"]]
        unit_prices = [claim["unit_price"] for claim in priced]

        result.append({
            "npi": npi,
            "ndc": ndc,
            "fills": len(group),
            "reverted": sum(claim["is_revert"] for claim in group),
            # None when every claim in the group was reverted
            "avg_price": round(sum(unit_prices) / len(unit_prices), 2) if unit_prices else None,
            "total_price": round(sum(claim["price"] for claim in priced), 2),
        })
    return result


def top_chains(claims, include_reverted=False):
    """Return the 2 chains with the lowest average unit price for each drug."""
    unit_prices = defaultdict(list)
    for claim in claims:
        if include_reverted or not claim["is_revert"]:
            unit_prices[(claim["ndc"], claim["chain"])].append(claim["unit_price"])

    chains_by_ndc = defaultdict(list)
    for (ndc, chain), prices in unit_prices.items():
        chains_by_ndc[ndc].append({"name": chain, "avg_price": round(sum(prices) / len(prices), 2)})

    # lowest price first
    return [
        {"ndc": ndc, "chain": sorted(chains, key=lambda chain: chain["avg_price"])[:2]}
        for ndc, chains in sorted(chains_by_ndc.items())
    ]


def most_prescribed_quantities(claims, top_n=None):
    """Return the most common quantities for each drug, or all of them if top_n is None."""
    counts_by_ndc = defaultdict(Counter)
    for claim in claims:
        counts_by_ndc[claim["ndc"]][claim["quantity"]] += 1

    result = []
    for ndc, counts in sorted(counts_by_ndc.items()):
        # most frequent first; ties are broken by the smallest quantity
        quantities = sorted(counts, key=lambda quantity: (-counts[quantity], quantity))
        result.append({"ndc": ndc, "most_prescribed_quantity": quantities[:top_n]})
    return result
