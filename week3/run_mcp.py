#!/usr/bin/env python3
"""Standalone MCP server runner - no cwd dependency."""
import sys
import os

# Ensure the week3 directory is in the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server.main import mcp

if __name__ == "__main__":
    mcp.run(transport="stdio")
