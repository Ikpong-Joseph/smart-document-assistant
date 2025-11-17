#!/bin/bash

# Setup script for RAG Document Assistant
# This script automates the environment setup process

set -e  # Exit on error

echo "========================================="
echo "RAG Document Assistant - Setup Script"
echo "========================================="
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.9"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo -e "${RED}Error: Python 3.9+ is required. Found version $python_version${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python $python_version detected${NC}"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "genai-document-assistant" ]; then
    echo -e "${YELLOW}Warning: Virtual environment already exists. Skipping creation.${NC}"
else
    python3 -m venv genai-document-assistant
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source genai-document-assistant/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${NC}"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✓ Pip upgraded${NC}"
echo ""

# Install dependencies
echo "Installing dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}⚠ Please edit .env and add your API keys${NC}"
else
    echo -e "${YELLOW}Warning: .env file already exists. Skipping creation.${NC}"
fi
echo ""

# Create necessary directories
echo "Creating data directories..."
mkdir -p data/vector_store data/uploads
echo -e "${GREEN}✓ Data directories created${NC}"
echo ""

# Create Streamlit config
echo "Creating Streamlit configuration..."
mkdir -p .streamlit
cat > .streamlit/config.toml << 'EOF'
[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = true

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#FF4B4B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"
EOF
echo -e "${GREEN}✓ Streamlit configuration created${NC}"
echo ""

# Run tests (optional)
echo "Would you like to run tests to verify installation? (y/n)"
read -r run_tests
if [ "$run_tests" = "y" ] || [ "$run_tests" = "Y" ]; then
    echo "Running tests..."
    pytest tests/ -v || echo -e "${YELLOW}Warning: Some tests failed. This is normal if you haven't configured API keys yet.${NC}"
fi
echo ""

echo "========================================="
echo -e "${GREEN}Setup complete!${NC}"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env and add your OpenAI API key"
echo "2. Activate the virtual environment: source genai-document-assistant/bin/activate"
echo "3. Run the application: streamlit run app.py"
echo ""
echo "For more information, see README.md"
echo ""
