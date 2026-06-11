import json
import os
import time

import requests

CACHE_FILE = "crypto_cache.json"
CACHE_SECONDS = 300  # 5 minutes

COINS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
}

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0"
})


def load_cache(allow_stale=False):
    """
    Load cached prices.

    If allow_stale=False:
        Returns cache only if it is still fresh.

    If allow_stale=True:
        Returns cache regardless of age.
    """
    if not os.path.exists(CACHE_FILE):
        return {}

    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        prices = data.get("prices", {})
        timestamp = data.get("ts", 0)

        age = time.time() - timestamp

        if allow_stale or age < CACHE_SECONDS:
            return prices

    except Exception:
        pass

    return {}


def save_cache(prices):
    """Save prices to cache."""
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "ts": time.time(),
                    "prices": prices
                },
                f,
                indent=2
            )
    except Exception:
        pass


def fetch_prices():
    """Fetch fresh prices from CoinGecko."""
    ids = ",".join(COINS.values())

    url = (
        "https://api.coingecko.com/api/v3/simple/price"
        f"?ids={ids}&vs_currencies=usd"
    )

    response = session.get(url, timeout=30)
    response.raise_for_status()

    data = response.json()

    prices = {}

    for symbol, coin_id in COINS.items():
        usd_price = data.get(coin_id, {}).get("usd")

        if usd_price is not None:
            prices[symbol] = round(float(usd_price), 2)

    return prices


def get_crypto_prices():
    """Get prices using cache when possible."""
    cached = load_cache()

    if cached:
        print("Using cached data")
        return cached

    try:
        prices = fetch_prices()

        if prices:
            save_cache(prices)
            print("Fetched fresh prices from CoinGecko")

        return prices

    except Exception as e:
        print(f"CoinGecko error: {e}")

        stale_cache = load_cache(allow_stale=True)

        if stale_cache:
            print("Using stale cached data")
            return stale_cache

        return {}


def show_prices():
    prices = get_crypto_prices()

    if not prices:
        print("No data available.")
        return

    print("\nCrypto Prices (USD)")
    print("-" * 25)

    for symbol, price in sorted(prices.items()):
        print(f"{symbol}: ${price:,.2f}")


if __name__ == "__main__":
    show_prices()