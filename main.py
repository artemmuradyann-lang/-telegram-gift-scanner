from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from collections import defaultdict
from typing import Optional

app = FastAPI(title="Telegram Gift Scanner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Хранилище полученных объявлений
gifts = []


class Gift(BaseModel):
    collection: str
    model: str
    backdrop: str
    symbol: str
    number: Optional[str] = None
    price: Optional[float] = None
    marketplace: Optional[str] = None
    url: Optional[str] = None


@app.get("/")
def home():
    return {
        "name": "Telegram Gift Scanner",
        "status": "working"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/listings/import")
def import_gifts(items: list[Gift]):
    added = 0

    for item in items:
        gifts.append(item.model_dump())
        added += 1

    return {
        "imported": added,
        "total": len(gifts)
    }


@app.get("/api/groups")
def find_duplicates():

    groups = defaultdict(list)

    for gift in gifts:

        key = (
            gift["collection"].lower(),
            gift["model"].lower(),
            gift["backdrop"].lower(),
            gift["symbol"].lower()
        )

        groups[key].append(gift)

    result = []

    for key, items in groups.items():

        if len(items) < 2:
            continue

        result.append({
            "collection": key[0],
            "model": key[1],
            "backdrop": key[2],
            "symbol": key[3],
            "count": len(items),
            "gifts": items
        })

    return sorted(
        result,
        key=lambda x: x["count"],
        reverse=True
    )


@app.delete("/api/listings")
def clear_listings():
    gifts.clear()
    return {"status": "cleared"}
