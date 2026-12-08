from collections import defaultdict


def normalize(value):
    return str(value or "").strip().casefold()


def group_duplicates(gifts):
    groups = defaultdict(list)

    for gift in gifts:
        key = (
            normalize(gift.get("collection")),
            normalize(gift.get("model")),
            normalize(gift.get("backdrop")),
            normalize(gift.get("symbol"))
        )

        groups[key].append(gift)

    results = []

    for key, items in groups.items():
        if len(items) < 2:
            continue

        marketplaces = sorted({
            item.get("marketplace") or "Unknown"
            for item in items
        })

        results.append({
            "collection": key[0],
            "model": key[1],
            "backdrop": key[2],
            "symbol": key[3],
            "count": len(items),
            "marketplaces": marketplaces,
            "gifts": items
        })

    return sorted(
        results,
        key=lambda item: item["count"],
        reverse=True
    )
