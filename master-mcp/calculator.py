from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("calculator")


@mcp.tool()
async def add(x: int, y: int) -> int:
    """Add two numbers."""
    return x + y

@mcp.tool()
async def subtract(x: int, y: int) -> int:
    """Subtract two numbers."""
    return x - y

@mcp.tool()
async def multiply(x: int, y: int) -> int:
    """Multiply two numbers."""
    return x * y

@mcp.tool()
async def divide(x: int, y: int) -> float:
    """Divide two numbers."""
    if y == 0:
        return "Cannot divide by zero."
    return x / y


def main():
    # Initialize and run the server
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()