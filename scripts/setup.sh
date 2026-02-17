#!/bin/bash
# DirtWing — Setup script
# Run: chmod +x scripts/setup.sh && ./scripts/setup.sh

set -e

echo "🪁 DirtWing — Installation"
echo "=========================="

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python: $PYTHON_VERSION"

# Create virtual environment
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate
echo "Virtual environment activated"

# Upgrade pip
pip install --upgrade pip

# Install PyTorch (adjust for your CUDA version)
echo ""
echo "Installing PyTorch..."
echo "NOTE: Adjust the CUDA version below for your system"
echo "  - CPU only: pip install torch torchvision"
echo "  - CUDA 12.1: pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121"
echo ""
pip install torch torchvision

# Install PyG
echo "Installing PyTorch Geometric..."
pip install torch-geometric
pip install torch-scatter torch-sparse -f https://data.pyg.org/whl/torch-$(python -c "import torch; print(torch.__version__)").html

# Install remaining dependencies
echo "Installing project dependencies..."
pip install -r requirements.txt

# Install project in development mode
pip install -e ".[dev]"

echo ""
echo "✅ DirtWing installed successfully!"
echo ""
echo "Next steps:"
echo "  1. Review config/default_params.yaml"
echo "  2. Read docs/CONVERSATION_CONTEXT.md for full context"
echo "  3. Start with: python -c 'import torch_geometric; print(\"PyG OK\")'"
echo ""
echo "Claude Code integration:"
echo "  claude --project DirtWing"
echo ""
