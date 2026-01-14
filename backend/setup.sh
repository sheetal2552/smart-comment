#!/bin/bash
# Setup script for Cortech Talent Backend
# This script automates the initial setup process

set -e  # Exit on error

echo "🚀 Setting up Cortech Talent Backend..."
echo ""

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "📦 Poetry not found. Installing Poetry..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
    echo "✅ Poetry installed successfully!"
    echo ""
else
    echo "✅ Poetry is already installed"
    echo ""
fi

# Display Poetry version
poetry --version
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "🔧 Creating virtual environment..."
    poetry config virtualenvs.in-project true
    echo "✅ Virtual environment configured"
    echo ""
fi

# Install dependencies
echo "📦 Installing dependencies..."
poetry install --with dev
echo "✅ Dependencies installed!"
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "🔐 Creating .env file from .env.example..."
        cp .env.example .env
        echo "⚠️  Please update .env with your configuration"
        echo ""
    else
        echo "⚠️  .env.example not found. Please create .env manually"
        echo ""
    fi
else
    echo "✅ .env file already exists"
    echo ""
fi

# Run migrations
echo "🗄️  Running database migrations..."
poetry run python manage.py migrate
echo "✅ Migrations completed!"
echo ""

# Create superuser prompt
echo "👤 Would you like to create a superuser? (y/n)"
read -r create_superuser
if [ "$create_superuser" = "y" ] || [ "$create_superuser" = "Y" ]; then
    poetry run python manage.py createsuperuser
    echo ""
fi

# Install pre-commit hooks
echo "🪝 Installing pre-commit hooks..."
poetry run pre-commit install
echo "✅ Pre-commit hooks installed!"
echo ""

echo "🎉 Setup completed successfully!"
echo ""
echo "📝 Next steps:"
echo "  1. Update .env with your configuration"
echo "  2. Run: poetry run python manage.py runserver"
echo "  3. Visit: http://localhost:8000/api/docs/"
echo ""
echo "📚 Useful commands:"
echo "  - Start dev server: poetry run python manage.py runserver"
echo "  - Run tests: poetry run pytest"
echo "  - Format code: poetry run black apps/"
echo "  - Check code: poetry run flake8 apps/"
echo "  - Enter shell: poetry shell"
echo ""
