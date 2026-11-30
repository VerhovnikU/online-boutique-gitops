#!/usr/bin/env python3
"""Exercise the Online Boutique demo purchase through the loopback frontend."""
import argparse
import html
import http.cookiejar
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def plain(markup):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def run_checkout(port, evidence):
    client = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
    )

    def request(path, fields=None):
        data = urllib.parse.urlencode(fields).encode() if fields else None
        with client.open(f"http://127.0.0.1:{port}{path}", data, timeout=30) as response:
            if response.status != 200:
                raise RuntimeError(f"{path} returned {response.status}")
            return response.read().decode()

    home = request("/")
    product_id = re.search(r'href="/product/([A-Z0-9]+)"', home)[1]
    product = request("/product/" + product_id)
    name = plain(re.search(r"<h2>(.*?)</h2>", product, re.S)[1])
    cart = plain(request("/cart", {"product_id": product_id, "quantity": 2}))
    if name not in cart or "Quantity: 2" not in cart or "Total" not in cart:
        raise RuntimeError("The cart does not show the expected product, quantity and total")
    confirmation = request("/cart/checkout", {
        "email": "demo@example.com", "street_address": "1 Test Street",
        "zip_code": "10001", "city": "Test", "state": "NY", "country": "United States",
        "credit_card_number": "4111111111111111", "credit_card_expiration_month": "12",
        "credit_card_expiration_year": str(datetime.now().year + 2), "credit_card_cvv": "123",
    })
    text = plain(confirmation)
    order = re.search(r"Confirmation #\s+([A-Za-z0-9-]+)", text)
    if "Your order is complete!" not in text or "Total Paid" not in text or not order:
        raise RuntimeError("Checkout returned no completed order and total")
    evidence.mkdir(parents=True, exist_ok=False)
    (evidence / "confirmation.html").write_text(confirmation)
    (evidence / "purchase.json").write_text(json.dumps({
        "utc": datetime.now(timezone.utc).isoformat(), "product": product_id,
        "name": name, "quantity": 2, "order": order[1], "status": "PASS",
    }, indent=2))
    print("PASS", name, order[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path, help="New evidence directory")
    parser.add_argument("--port", type=int, default=8081)
    args = parser.parse_args()
    run_checkout(args.port, args.evidence)
