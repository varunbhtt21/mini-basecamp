# 🚀 Quick Start Guide

Get the Mini Basecamp backend running in 5 minutes!

## Prerequisites

- Python 3.11 or higher
- UV package manager (or pip)

## Setup Steps

### 1. Install UV (if not installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Create Virtual Environment

```bash
cd mini-basecamp/backend
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install Dependencies

```bash
uv pip install -e .
```

### 4. Run the Server

```bash
python run_dev.py
```

That's it! 🎉

## Access Points

- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/api/docs
- **Health**: http://localhost:8000/health

## What's Next?

1. Read the [README.md](README.md) for detailed documentation
2. Check [docs/SETUP.md](docs/SETUP.md) for development guide
3. Review [docs/prd.md](docs/prd.md) for product requirements
4. Start implementing features following the DDD structure!

## Project Structure

```
app/
├── models/      # Domain models (User, Project, Message, etc.)
├── services/    # Business logic
├── routers/     # API endpoints
├── database/    # Database connection
├── core/        # Configuration & security
└── utils/       # Utilities
```

## Adding Your First Feature

1. Create models in `app/models/your_domain/`
2. Create service in `app/services/your_domain/`
3. Create router in `app/routers/your_domain/`
4. Register router in `app/main.py`

Happy coding! 🚀
