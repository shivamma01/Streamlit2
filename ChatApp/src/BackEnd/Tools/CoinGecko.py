import requests

def get_cryptocurrency_price(crypto: str) -> str:
    """
    Gets the price of a cryptocurrency.

    Args:
        crypto: symbol of the cryptocurrency (e.g., "bitcoin", "ethereum").
    """
    try:
        # Use CoinGecko API to fetch current price in USD
        url = "https://api.coingecko.com/api/v3/simple/price"
        params = {"ids": crypto.lower(), "vs_currencies": "usd"}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        price = data.get(crypto.lower(), {}).get("usd")

        if price is not None:
            return f"The price of {crypto} is ${price} USD."
        else:
            return f"Price for {crypto} not found."
    except Exception as e:
        return f"Error fetching price for {crypto}: {e}"