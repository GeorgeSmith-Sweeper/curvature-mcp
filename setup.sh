#!/bin/bash
# Setup script for Curvature MCP Server

set -e

echo "🚀 Setting up Curvature MCP Server..."
echo ""

# Create virtual environment
if [ ! -d "mcp_server/venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv mcp_server/venv
else
    echo "✓ Virtual environment already exists"
fi

# Install dependencies
echo "📥 Installing dependencies..."
mcp_server/venv/bin/pip install --upgrade pip
mcp_server/venv/bin/pip install -r mcp_server/requirements.txt

# Install osmium for data processing
echo "📥 Installing osmium (for OSM data processing)..."
mcp_server/venv/bin/pip install osmium

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Install curvature library:"
echo "   git clone https://github.com/adamfranco/curvature.git"
echo "   cd curvature && pip install -e ."
echo ""
echo "2. Download and process OSM data:"
echo "   curl -L -o /tmp/region.osm.pbf https://download.geofabrik.de/..."
echo "   [Process with curvature pipeline]"
echo ""
echo "3. Use with Claude Code:"
echo "   Just ask Claude to load your data!"
echo ""
echo "For more details, see README.md"
