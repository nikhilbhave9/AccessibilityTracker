"""Step through search / scoring without curl.

Edit SCENARIO below, set breakpoints in:
  - app/apis/v1/search.py
  - app/services/geocoding.py
  - app/services/nearby_place_normalize.py
  - app/services/google_places.py  (get_accessibility_score)

Then F5 → "Pipeline: debug_pipeline.py (no HTTP)".

Needs backend/.env with GOOGLE_MAPS_API_KEY (even "score"/"normalize"
import settings at module load). "search" also needs a real Places key
and network.
"""

from __future__ import annotations

import asyncio
from pprint import pprint

from app.apis.v1.search import search
from app.schemas.search import AccessibilityPriorities, SearchRequest
from app.services.google_places import google_places_service
from app.services.nearby_place_normalize import normalize_nearby_place

# "search"    — full POST /search path (Nominatim + Google)
# "score"     — default weights, entrance+parking only (quiz Q9)
# "normalize" — missing accessibilityOptions vs all-false flags
SCENARIO = "score"


async def run_search() -> None:
    body = SearchRequest(
        query="Khan Market, New Delhi, Delhi",
        radius=2000,
        place_type="cafe",
    )
    results = await search(body)
    print(f"{len(results)} places with score > 0")
    if results:
        pprint(results[0].model_dump())


async def run_score() -> None:
    options = {
        "wheelchair_accessible_entrance": True,
        "wheelchair_accessible_parking": True,
        "wheelchair_accessible_restroom": False,
        "wheelchair_accessible_seating": False,
    }
    result = await google_places_service.get_accessibility_score(
        options,
        AccessibilityPriorities(),
    )
    pprint(result.model_dump())


def run_normalize() -> None:
    missing = normalize_nearby_place(
        {
            "displayName": {"text": "No a11y blob", "languageCode": "en"},
            "formattedAddress": "Example St",
            "location": {"latitude": 28.63, "longitude": 77.22},
        }
    )
    all_false = normalize_nearby_place(
        {
            "displayName": {"text": "All flags false", "languageCode": "en"},
            "formattedAddress": "Example St",
            "location": {"latitude": 28.63, "longitude": 77.22},
            "accessibilityOptions": {
                "wheelchairAccessibleEntrance": False,
                "wheelchairAccessibleParking": False,
                "wheelchairAccessibleRestroom": False,
                "wheelchairAccessibleSeating": False,
            },
        }
    )
    print("missing accessibilityOptions →", missing["accessibility_options"])
    print("all-false flags →", all_false["accessibility_options"])


def main() -> None:
    if SCENARIO == "search":
        asyncio.run(run_search())
    elif SCENARIO == "score":
        asyncio.run(run_score())
    elif SCENARIO == "normalize":
        run_normalize()
    else:
        raise SystemExit(f"Unknown SCENARIO={SCENARIO!r}")


if __name__ == "__main__":
    main()
