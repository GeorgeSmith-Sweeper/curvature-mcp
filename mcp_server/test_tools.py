#!/usr/bin/env python3
"""
Test script for Curvature MCP tools

This script tests the MCP tools locally without requiring the full MCP server.
Useful for development and debugging.

Usage:
    python mcp_server/test_tools.py [path_to_msgpack_file]
"""

import asyncio
import json
import sys
from pathlib import Path

from mcp_server.tools import (
    load_curvature_data_tool,
    search_roads_tool,
    get_road_details_tool,
    list_loaded_datasets_tool
)

async def test_tools(msgpack_file: str = None):
    """Test all curvature MCP tools"""

    print("=" * 80)
    print("Testing Curvature MCP Tools")
    print("=" * 80)

    # Test 1: List loaded datasets (should be empty)
    print("\n[1] Testing list_loaded_datasets (should be empty initially)...")
    result = await list_loaded_datasets_tool.execute({})
    print(json.dumps(result, indent=2))

    # If no msgpack file provided, try to find one
    if not msgpack_file:
        possible_files = [
            "/tmp/vermont-latest.msgpack",
            "/tmp/colorado-latest.msgpack",
        ]
        for f in possible_files:
            if Path(f).exists():
                msgpack_file = f
                print(f"\nFound msgpack file: {msgpack_file}")
                break

    if not msgpack_file:
        print("\n⚠️  No msgpack file provided or found.")
        print("To test with data, run:")
        print("  python mcp_server/test_tools.py /path/to/data.msgpack")
        return

    # Test 2: Load curvature data
    print(f"\n[2] Testing load_curvature_data with {msgpack_file}...")
    try:
        result = await load_curvature_data_tool.execute({
            "file_path": msgpack_file,
            "data_id": "test_data"
        })
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"Error loading data: {e}")
        return

    # Test 3: List loaded datasets (should show our dataset now)
    print("\n[3] Testing list_loaded_datasets (should show test_data)...")
    result = await list_loaded_datasets_tool.execute({})
    print(json.dumps(result, indent=2))

    # Test 4: Search for very curvy roads
    print("\n[4] Testing search_roads (curvature >= 300)...")
    result = await search_roads_tool.execute({
        "data_id": "test_data",
        "min_curvature": 300,
        "limit": 5
    })
    print(json.dumps(result, indent=2))

    # Test 5: Search with multiple filters
    print("\n[5] Testing search_roads (curvature >= 100, length >= 5km)...")
    result = await search_roads_tool.execute({
        "data_id": "test_data",
        "min_curvature": 100,
        "min_length_km": 5,
        "limit": 10
    })
    print(json.dumps(result, indent=2))

    # Test 6: Get details for a specific road
    if result.get('results'):
        first_road = result['results'][0]
        road_name = first_road['name']
        print(f"\n[6] Testing get_road_details for '{road_name}'...")
        result = await get_road_details_tool.execute({
            "data_id": "test_data",
            "name": road_name
        })
        print(json.dumps(result, indent=2))
    else:
        print("\n[6] Skipping get_road_details (no roads found)")

    # Test 7: Search by name
    print("\n[7] Testing search_roads (name contains 'route')...")
    result = await search_roads_tool.execute({
        "data_id": "test_data",
        "name_contains": "route",
        "limit": 5
    })
    print(json.dumps(result, indent=2))

    print("\n" + "=" * 80)
    print("All tests completed successfully! ✓")
    print("=" * 80)

if __name__ == "__main__":
    msgpack_file = sys.argv[1] if len(sys.argv) > 1 else None
    asyncio.run(test_tools(msgpack_file))
