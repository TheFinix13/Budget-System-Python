# Quick Start - PostgreSQL Setup

<<<<<<< HEAD
## ⚠️ Important: Working Directory
**All commands in this guide must be run from the project root directory:**
```bash
cd /Users/chocolatebabyfiyinx/PycharmProjects/BudgetV3
```

The project root is where `manage.py` and `requirements.txt` are located.

=======
>>>>>>> fca462843758706584c256c52ce188cb8684abac
## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Set Up Database

### Option A: Using the Setup Script (Recommended)

```bash
./setup_database.sh
```

### Option B: Manual Setup

1. **Create the database:**
```bash
psql postgres
```

Then in psql:
```sql
CREATE DATABASE budgetv3_db;
\q
```

2. **Create .env file:**
Create a file named `.env` in the project root with:
```env
DB_NAME=budgetv3_db
DB_USER=postgres
DB_PASSWORD=your_password_here
DB_HOST=localhost
DB_PORT=5432

SECRET_KEY=django-insecure-$*75&3(4niq)v1*gxa1eg&5)kec7s(8wzef%10&zt*1-0sl)-@
DEBUG=True
```

**Important:** Replace `your_password_here` with your PostgreSQL password (or leave empty if no password).

## Step 3: Run Migrations

```bash
python manage.py migrate
```

## Step 4: Populate Organization Types

```bash
python manage.py populate_organization_types
```

## Step 5: Create Superuser

```bash
python manage.py createsuperuser
```

## Step 6: Run Server

```bash
python manage.py runserver
```

Visit: `http://127.0.0.1:8000/`

## Troubleshooting

### PostgreSQL not running?
```bash
# macOS
brew services start postgresql@14

# Check status
brew services list
```

### Can't connect to database?
1. Check if PostgreSQL is running: `pg_isready`
2. Verify database exists: `psql -l`
3. Check .env file has correct credentials
4. Try connecting manually: `psql -U postgres -d budgetv3_db`

### Permission denied?
Make sure your PostgreSQL user has the right permissions:
```sql
ALTER USER postgres CREATEDB;
GRANT ALL PRIVILEGES ON DATABASE budgetv3_db TO postgres;
```

