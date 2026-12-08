import os
import time
import httpx

from typing import Optional


BASE_URL = "https://portal-market.com/partners/nfts/search"


def get_attribute(attributes, name):
    for attribute in attributes or []:
        attribute_name = (
            attribute.get("type")
            or attribute.get("name")
            or attribute.get("trait_type")
        )

        if str(attribute_name).lower() == name.lower():
            return attribute.get("value") or attribute.get("value_name")

    return None


def normalize_gift(item):

    attributes = item.get("attributes", [])

    price = item.get("price")

    try:
        price = float(price) if price is not None else None
    except (ValueError, TypeError):
        price = None

    return {
        "collection": item.get("name", "Unknown"),
        "model": get_attribute(attributes, "model"),
        "backdrop": get_attribute(attributes, "backdrop"),
        "symbol": get_attribute(attributes, "symbol"),
        "number": str(
            item.get("external_collection_number", "")
        ),
        "price": price,
        "marketplace": "Portals",
        "url": None,
        "external_id": item.get("id")
    }


def fetch_listings(max_pages=5):

    token = os.getenv("PORTALS_API_KEY")

    if not token:
        raise RuntimeError(
            "PORTALS_API_KEY is not configured"
        )

    headers = {
        "Authorization": f"partners {token}"
    }

    gifts = []

    with httpx.Client(
        timeout=30,
        headers=headers
    ) as client:

        for page in range(max_pages):

            params = {
                "status": "listed",
                "limit": 100,
                "offset": page * 100
            }

            response = client.get(
                BASE_URL,
                params=params
            )

            response.raise_for_status()

            data = response.json()

            results = data.get("results", [])

            if not results:
                break

            for item in results:

                gift = normalize_gift(item)

                if all([
                    gift["model"],
                    gift["backdrop"],
                    gift["symbol"]
                ]):
                    gifts.append(gift)

            if len(results) < 100:
                break

            time.sleep(1.1)

    return gifts
