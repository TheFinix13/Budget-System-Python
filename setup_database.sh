#!/bin/bash

# Budget System V3 - Database Setup Script
# This script helps set up the PostgreSQL database for the application

set -e

echo "=========================================="
echo "Budget System V3 - Database Setup"
echo "=========================================="
echo ""

# Database configuration
DB_NAME="budgetv3_db"
DB_USER="${DB_USER:-postgres}"
DB_PASSWORD="${DB_PASSWORD:-}"

# Check if PostgreSQL is running
if ! pg_isready -q; then
    echo "❌ PostgreSQL is not running. Please start PostgreSQL first."
    echo "   On macOS: brew services start postgresql@14"
    exit 1
fi

echo "✓ PostgreSQL is running"
echo ""

# Check if database exists
if psql -U "$DB_USER" -lqt | cut -d \| -f 1 | grep -qw "$DB_NAME"; then
    echo "⚠ Database '$DB_NAME' already exists."
    read -p "Do you want to drop and recreate it? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Dropping database '$DB_NAME'..."
        psql -U "$DB_USER" -c "DROP DATABASE IF EXISTS $DB_NAME;"
        echo "✓ Database dropped"
    else
        echo "Using existing database '$DB_NAME'"
        exit 0
    fi
fi

# Create database
echo "Creating database '$DB_NAME'..."
psql -U "$DB_USER" -c "CREATE DATABASE $DB_NAME;"
echo "✓ Database created successfully"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << EOF
# Database Configuration
DB_NAME=$DB_NAME
DB_USER=$DB_USER
DB_PASSWORD=$DB_PASSWORD
DB_HOST=localhost
DB_PORT=5432

# Django Configuration
SECRET_KEY=django-insecure-$*75&3(4niq)v1*gxa1eg&5)kec7s(8wzef%10&zt*1-0sl)-@
DEBUG=True
EOF
    echo "✓ .env file created"
    echo "⚠ Please update the DB_PASSWORD in .env file if your PostgreSQL user has a password"
else
    echo "⚠ .env file already exists. Please make sure it has the correct database configuration."
fi

echo ""
echo "=========================================="
echo "Database setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Update .env file with your database password (if needed)"
echo "2. Run: python manage.py migrate"
echo "3. Run: python manage.py populate_organization_types"
echo "4. Run: python manage.py createsuperuser"
echo "5. Run: python manage.py runserver"
echo ""

