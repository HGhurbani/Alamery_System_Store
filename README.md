# Alamery Grocery Store POS System

A desktop **Point of Sale (POS)** and store operations system built for small-to-medium grocery businesses.  
The application is designed to run **locally (offline-first)** with an Arabic RTL user interface, role-based access control, and SQLite persistence.

---

## Key Features

- **POS Sales Workflow** with cashier-focused screens
- **Inventory & Product Management**
- **Customers & Debt Tracking**
- **Suppliers & Purchase Invoices**
- **Sales/Purchase Returns**
- **Expense Management**
- **Shift Management**
- **Reports** (including permission-based report visibility)
- **Settings & Backup Management**
- **Role-based Permissions** and secure password hashing (bcrypt)
- **Automatic backup on application close**

---

## Tech Stack

- **Python 3.12+**
- **PySide6** (Desktop UI)
- **SQLAlchemy** (ORM)
- **SQLite** (local database)

---

## Requirements

- Python 3.12 or later
- Windows, Linux, or macOS

---

## Installation

```bash
# 1) Create a virtual environment (recommended)
python -m venv venv

# 2) Activate it
# Windows:
venv\Scripts\activate

# Linux/macOS:
source venv/bin/activate

# 3) Install dependencies
pip install -r requirements.txt
```

---

## Run the Application

```bash
python main.py
```

---

## Database Initialization & Seeding

```bash
# Create database tables only
python scripts/init_db.py

# Create tables + seed initial data (owner, cashier, units, etc.)
python scripts/init_db.py --seed
```

### Default Credentials

- **Owner:** `owner` / `owner123`
- **Cashier:** `cashier` / `cashier123`

If your database was created before the bcrypt password upgrade, run:

```bash
python scripts/init_db.py --update-passwords
```

---

## Project Structure

```text
Alamery_System_Store/
├── config/                 # Global app and path settings
│   └── settings.py
├── data/                   # SQLite DB + generated backups (auto-created)
├── docs/
│   └── SCHEMA.md           # Database schema reference
├── scripts/
│   ├── init_db.py          # DB initialization and optional seeding
│   └── seed_data.py        # Seed/default data logic
├── src/
│   ├── core/               # Database/session/security/permissions core
│   ├── models/             # SQLAlchemy domain models
│   ├── repositories/       # Data access layer
│   ├── services/           # Business logic layer
│   └── ui/                 # PySide6 windows and dialogs
├── main.py                 # Application entry point
├── requirements.txt
└── README.md
```

---

## Notes

- The UI is optimized for **Arabic RTL layouts**.
- The application is intended for **local/internal business usage**.
- Database and backups are stored inside the `data/` directory.

---

## License

Internal use only — Alamery Grocery Store.
