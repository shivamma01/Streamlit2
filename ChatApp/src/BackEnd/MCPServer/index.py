from mcp.server import MCPServer
from BackEnd.Tools.Weather import get_weather
from BackEnd.Tools.CoinGecko import get_cryptocurrency_price

mcp = MCPServer("ChatApp")

@mcp.tool()
def mcp_get_weather(location: str) -> str: 
    return get_weather(location)

@mcp.tool() 
def mcp_get_cryptocurrency_price(crypto: str) -> str: 
    return get_cryptocurrency_price(crypto)


if __name__ == "__main__":
    mcp.run(transport="stdio")