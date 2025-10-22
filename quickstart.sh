#!/bin/bash

# AI Sales Agent - Quick Start Script
# This script helps you get started quickly

set -e

echo "================================================"
echo "   AI Sales Agent - Quick Start Setup"
echo "================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.11"

if python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"; then
    echo -e "${GREEN}✓ Python $PYTHON_VERSION detected${NC}"
else
    echo -e "${RED}✗ Python 3.11+ required (found $PYTHON_VERSION)${NC}"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate || source venv/Scripts/activate 2>/dev/null || {
    echo -e "${YELLOW}⚠ Please activate manually: source venv/bin/activate${NC}"
}

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip > /dev/null
pip install -r requirements.txt > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${RED}✗ Dependency installation failed${NC}"
    exit 1
fi

# Setup .env file
echo ""
echo "Setting up environment configuration..."
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}✓ Created .env file from template${NC}"
        echo -e "${YELLOW}⚠ Please edit .env with your API keys${NC}"
    else
        echo -e "${YELLOW}⚠ .env.example not found, skipping${NC}"
    fi
else
    echo -e "${YELLOW}⚠ .env file already exists${NC}"
fi

# Check for required API keys
echo ""
echo "Checking API key configuration..."

if grep -q "your_openai_key_here" .env 2>/dev/null; then
    echo -e "${YELLOW}⚠ OpenAI API key not configured${NC}"
    echo "   Please add your OpenAI API key to .env"
fi

if grep -q "your_anthropic_key_here" .env 2>/dev/null; then
    echo -e "${YELLOW}⚠ Anthropic API key not configured${NC}"
    echo "   Please add your Anthropic API key to .env"
fi

# Check PostgreSQL
echo ""
echo "Checking PostgreSQL..."
if command -v psql &> /dev/null; then
    echo -e "${GREEN}✓ PostgreSQL CLI detected${NC}"
else
    echo -e "${YELLOW}⚠ PostgreSQL CLI not found${NC}"
    echo "   Please ensure PostgreSQL is installed and running"
fi

# Initialize database
echo ""
echo "Would you like to initialize the database now? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo "Initializing database..."
    python scripts/init_db.py
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Database initialized${NC}"
    else
        echo -e "${RED}✗ Database initialization failed${NC}"
        echo "   Check your PostgreSQL connection settings in .env"
    fi
fi

# Add sample leads
echo ""
echo "Would you like to add sample leads for testing? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo "Adding sample leads..."
    python scripts/add_sample_leads.py
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Sample leads added${NC}"
    else
        echo -e "${YELLOW}⚠ Sample leads not added${NC}"
    fi
fi

# Setup complete
echo ""
echo "================================================"
echo -e "${GREEN}   Setup Complete!${NC}"
echo "================================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Configure API keys in .env file:"
echo "   - OPENAI_API_KEY or ANTHROPIC_API_KEY"
echo "   - Email service credentials"
echo ""
echo "2. Try the CLI:"
echo "   python main.py --status"
echo "   python main.py --add-lead"
echo "   python main.py --help"
echo ""
echo "3. Or start the API server:"
echo "   uvicorn api.main:app --reload"
echo "   Then visit: http://localhost:8000/docs"
echo ""
echo "4. Run examples:"
echo "   python examples/basic_usage.py"
echo ""
echo "5. Read the documentation:"
echo "   - README.md - Quick start"
echo "   - USAGE_GUIDE.md - Complete guide"
echo "   - ADVANCED_GUIDE.md - Advanced features"
echo ""
echo "================================================"
echo "Happy selling! 🚀"
echo "================================================"

