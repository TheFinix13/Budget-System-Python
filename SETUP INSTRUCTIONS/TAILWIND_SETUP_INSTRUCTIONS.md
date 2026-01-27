# Quick Start - Tailwind Setup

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
pip install -r django-tailwind
```

<<<<<<< HEAD
**Note:** The Tailwind setup requires `django-tailwind` to be in your `requirements.txt`. If it's not there, add it first.

=======
>>>>>>> fca462843758706584c256c52ce188cb8684abac
## Step 2: Initialize the Dependency by creating an App
```bash
python manage.py tailwind init
```

It’ll ask for an app name: "frontend"

## Step 3: add both tailwind and your new app (e.g., frontend) to your INSTALLED_APPS in settings.py:

INSTALLED_APPS = [
    'tailwind',
    'frontend',
]

## Step 4: set the theme app name in your settings.py:

TAILWIND_APP_NAME = 'frontend'

## Step 5: Install the required frontend dependencies::

```bash
python manage.py tailwind install
```

## Step 6: start the Tailwind watcher:

```bash
python manage.py tailwind start
```

This automatically watches and compiles your Tailwind CSS files while you’re editing templates.

