# Gold Trading Simulator

A Django-based paper-trading web application that simulates buying and selling 24K and 22K gold using virtual balances, a five-second background market ticker, weighted-average realized profit/loss tracking, interactive Chart.js visualizations, price alerts, a leaderboard, and a custom admin panel.

> **Simulation Notice:** All gold prices, balances, and trades in this project are simulated locally for learning and demonstration purposes. No real trading or real-money transactions take place.

---

## Project Overview & Purpose

Gold Trading Simulator was built as an AI-assisted web development project to practice server-rendered full-stack architecture with Django, relational database modeling for order and wallet ledgers, transactional balance updates, background management commands, and live-updating browser charts without relying on rate-limited external market APIs.

---

## Main Features

- **User Authentication & Profile:** Custom `User` model with registration, login, logout, profile viewing/editing, profile image upload, and virtual cash balance.
- **24K & 22K Gold Trading:** Simulated buy and sell orders with fees, transactional row locking (`select_for_update`), and `Decimal` precision arithmetic.
- **Portfolio & Realized Profit Tracking:** Live holdings breakdown by karat (`24K` and `22K`), weighted-average cost basis, and chronological realized profit/loss calculation (`trader/services.py`).
- **Five-Second Simulated Market Ticker:** Background script (`run_market.py`) triggers the `fetch_prices` Django management command every 5 seconds using a bounded random walk (`-25` to `+25` INR for 24K, deriving 22K as `24K × 22/24`).
- **Interactive Charts (Chart.js):** 24K vs 22K allocation doughnut chart, real-time polling price history chart (`/api/price-history/?range=...`), and equity growth curve.
- **12-Month Historical Seeding:** `seed_history.py` populates 12 monthly price points so charts have meaningful trend data immediately after setup.
- **Price Alerts:** Above/below target price alerts (`PriceAlert` model) evaluated by the `check_alerts` management command.
- **Simulated Wallet Flows:** Deposit and withdrawal request views (`DepositPayment` and `WithdrawRequest` models, with Razorpay test-mode integration).
- **Leaderboard & Custom Admin Panel:** Trader rankings plus custom admin views for dashboard metrics, user enable/disable toggles, price control, trade history, and analytics.

---

## Technologies Used

| Layer | Technologies |
|---|---|
| Backend | Python 3.9+, Django 4.2+, Django REST Framework (listed in `requirements.txt`), `requests`, `django-crispy-forms`, `razorpay`, `Pillow` |
| Frontend | Django HTML Templates, CSS3, JavaScript, Chart.js |
| Database | SQLite (`db.sqlite3`, default configuration in `settings.py`); `psycopg2-binary` is also listed in `requirements.txt` for optional PostgreSQL use |
| Background Jobs | Django custom management commands (`fetch_prices`, `check_alerts`) and `run_market.py` |

### AI Clarification

- **In-App AI Features:** None. This application uses deterministic Django business logic and a random-walk price simulation — it does **not** integrate an LLM or AI API inside the product.
- **AI-Assisted Development:** AI tools were used as assistance during development; application logic, simulation scripts, and documentation are maintained directly in this repository.

---

## Frontend & Backend Architecture

- **Frontend (Server-Rendered Django Templates):** Templates under `templates/registration/` and `trader/templates/` (`trader/`, `wallet/`, `admin/`) serve styled pages and consume JSON endpoints (`/api/price/`, `/api/price-history/`) to refresh Chart.js visualizations every 5 seconds in real-time mode.
- **Backend (Django Monolith):** The `trader` app handles authentication, trading workflows, transactional order/holding services (`trader/services.py`), custom admin views, JSON API routes (`trader/urls.py`), and management commands (`trader/management/commands/`).
- **Database Schema:** Models in `trader/models.py` define `User`, `Price`, `Holding`, `Order`, `Transaction`, `PriceAlert`, `DepositPayment`, and `WithdrawRequest`, tracked via migrations `0001` through `0007`.

---

## Project Structure

> **Note:** The active Django project lives inside `gold_trading/` (with `gold_trading/requirements.txt` including `Pillow` for profile images). A duplicate copy of the Django files also exists at the repository root from earlier commits; run commands from `gold_trading/` as documented below.

```text
gold_trading_simulator/
├── README.md
├── .gitignore
├── requirements.txt
└── gold_trading/                  # Active Django project directory
    ├── manage.py
    ├── requirements.txt           # Includes Pillow for ImageField uploads
    ├── run_market.py              # 5-second background ticker runner
    ├── seed_history.py            # Seeds 12 months of historical price points
    ├── gold_trading/              # Project settings, URLs, WSGI/ASGI
    │   ├── settings.py
    │   ├── urls.py
    │   ├── wsgi.py
    │   └── asgi.py
    ├── templates/registration/    # Login & registration templates
    └── trader/                    # Core Django app
        ├── models.py
        ├── forms.py
        ├── services.py            # Buy/sell transactions & realized P&L
        ├── urls.py
        ├── views.py
        ├── management/commands/
        │   ├── fetch_prices.py    # Random-walk 24K/22K price generator
        │   └── check_alerts.py    # Evaluates triggered PriceAlert rows
        ├── migrations/            # Schema migrations 0001–0007
        ├── templates/             # Trader, wallet, and admin HTML templates
        └── templatetags/
```

---

## Prerequisites

- Python 3.9+
- Git

---

## Installation & Local Development Setup

1. **Clone the repository and navigate to the Django project folder:**

   ```bash
   git clone https://github.com/Abusufiyan01/gold_trading_simulator.git
   cd gold_trading_simulator/gold_trading
   ```

2. **Create and activate a virtual environment:**

   - **Windows (PowerShell / CMD):**
     ```cmd
     python -m venv venv
     venv\Scripts\activate
     ```
   - **macOS / Linux:**
     ```bash
     python -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations (initializes local SQLite `db.sqlite3`):**

   ```bash
   python manage.py migrate
   ```

5. **Seed historical gold price data (recommended):**

   ```bash
   python seed_history.py
   ```

---

## Environment Variables & Configuration Notes

The default local setup runs directly on SQLite without requiring an external database server or `.env` file. If you configure optional integrations or move beyond local development, keep secrets in environment variables rather than source files:

- `GOLD_API_KEY` — optional environment variable read at the top of `settings.py` (currently overridden by a placeholder string later in the file for local demo mode).
- **Security hygiene note:** `settings.py` currently contains development/test configuration defaults (`SECRET_KEY`, `DEBUG = True`, and test-mode payment keys). Replace those with environment variables before using the app outside localhost.

---

## Running the Application Locally

Open **two terminal windows** inside `gold_trading/` with your virtual environment activated in both:

### Terminal 1 — Simulated Market Ticker

Updates 24K and 22K gold prices every 5 seconds using `fetch_prices`:

```bash
python run_market.py
```

### Terminal 2 — Django Development Server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000` in your browser.

To evaluate pending price alerts manually:

```bash
python manage.py check_alerts
```

*(Note: No application screenshots are currently stored in this repository.)*
