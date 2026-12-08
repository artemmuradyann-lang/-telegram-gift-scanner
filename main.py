from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from database import (
    initialize_database,
    save_gift,
    get_all_gifts,
    get_gift_count
)

from matcher import group_duplicates
from marketplaces.portals import fetch_listings
app = FastAPI(title="Telegram Gift Scanner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


class Gift(BaseModel):
    collection: str
    model: str
    backdrop: str
    symbol: str
    number: Optional[str] = None
    price: Optional[float] = None
    marketplace: Optional[str] = None
    url: Optional[str] = None
    external_id: Optional[str] = None


@app.on_event("startup")
def startup():
    initialize_database()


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

    for item in items:
        save_gift(item.model_dump())

    return {
        "imported": len(items),
        "total": get_gift_count()
    }


@app.get("/api/groups")
def find_duplicates():

    gifts = get_all_gifts()

    return group_duplicates(gifts)


@app.get("/api/stats")
def statistics():

    return {
        "total_gifts": get_gift_count(),
        "duplicate_groups": len(
            group_duplicates(get_all_gifts())
        )
    }
@app.post("/api/sync/portals")
def sync_portals():

    try:
        listings = fetch_listings(max_pages=5)

        saved = 0

        for gift in listings:
            save_gift(gift)
            saved += 1

        groups = group_duplicates(get_all_gifts())

        return {
            "status": "success",
            "marketplace": "Portals",
            "received": len(listings),
            "saved": saved,
            "total_in_database": get_gift_count(),
            "duplicate_groups": len(groups)
        }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }
