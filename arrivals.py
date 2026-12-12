#!/usr/bin/env python3
"""List tomorrow's arrivals from the Mews demo Connector API.

Requires environment variables:
    MEWS_CLIENT_TOKEN
    MEWS_ACCESS_TOKEN
"""
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, time, timedelta, timezone

BASE_URL = "https://api.mews-demo.com/api/connector/v1"
CLIENT_NAME = "arrivals.py 1.0"


def get_tokens():
    try:
        return os.environ["MEWS_CLIENT_TOKEN"], os.environ["MEWS_ACCESS_TOKEN"]
    except KeyError as missing:
        sys.exit(f"Missing environment variable: {missing}")


def post(endpoint, payload, tokens):
    body = {
        "ClientToken": tokens[0],
        "AccessToken": tokens[1],
        "Client": CLIENT_NAME,
        **payload,
    }
    req = urllib.request.Request(
        f"{BASE_URL}/{endpoint}",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as err:
        sys.exit(f"{endpoint} failed: HTTP {err.code} {err.read().decode(errors='replace')}")


def get_all(endpoint, payload, key, tokens):
    """Fetch every page of a paginated getAll endpoint."""
    items, cursor = [], None
    while True:
        limitation = {"Count": 1000}
        if cursor:
            limitation["Cursor"] = cursor
        data = post(endpoint, {**payload, "Limitation": limitation}, tokens)
        page = data.get(key, [])
        items.extend(page)
        cursor = data.get("Cursor")
        if not cursor or not page:
            return items


def main():
    tokens = get_tokens()

    # Tomorrow as a UTC day window (the hotel's own time zone may differ).
    tomorrow = datetime.now(timezone.utc).date() + timedelta(days=1)
    start = datetime.combine(tomorrow, time.min, timezone.utc)
    end = start + timedelta(days=1)
    fmt = "%Y-%m-%dT%H:%M:%SZ"

    reservations = get_all(
        "reservations/getAll/2023-06-06",
        {
            "ScheduledStartUtc": {"StartUtc": start.strftime(fmt), "EndUtc": end.strftime(fmt)},
            "States": ["Confirmed", "Optional"],
        },
        "Reservations",
        tokens,
    )
    if not reservations:
        print(f"No arrivals for {tomorrow}.")
        return

    customer_ids = sorted({r["AccountId"] for r in reservations if r.get("AccountId")})
    customers = get_all(
        "customers/getAll",
        {"CustomerIds": customer_ids, "Extent": {"Customers": True}},
        "Customers",
        tokens,
    ) if customer_ids else []
    names = {
        c["Id"]: " ".join(p for p in (c.get("FirstName"), c.get("LastName")) if p)
        for c in customers
    }

    category_ids = sorted({r["RequestedResourceCategoryId"] for r in reservations
                           if r.get("RequestedResourceCategoryId")})
    service_ids = sorted({r["ServiceId"] for r in reservations if r.get("ServiceId")})
    categories = get_all(
        "resourceCategories/getAll",
        {"ServiceIds": service_ids, "ResourceCategoryIds": category_ids},
        "ResourceCategories",
        tokens,
    ) if category_ids else []
    category_names = {
        c["Id"]: next(iter(c.get("Names", {}).values()), c.get("ShortName", c["Id"]))
        for c in categories
    }

    print(f"Arrivals for {tomorrow} ({len(reservations)}):")
    print(f"{'Number':<12} {'Guest':<30} Room category")
    for r in sorted(reservations, key=lambda r: r.get("ScheduledStartUtc", "")):
        guest = names.get(r.get("AccountId"), "Unknown guest")
        category = category_names.get(r.get("RequestedResourceCategoryId"), "Unknown")
        print(f"{r.get('Number', '?'):<12} {guest:<30} {category}")


if __name__ == "__main__":
    main()
