# Gold Trading Simulator

A Django-based Gold Trading Simulator project with real-time simulated price updates.

## Prerequisites

- Python 3.9+
- Git

## Setup and Installation

1. **Clone the repository** (if you haven't already):
   ```bash
   git clone https://github.com/Abusufiyan01/gold_trading_simulator.git
   cd gold_trading_simulator
   ```

2. **Navigate to the project folder**:
   ```bash
   cd gold_trading
   ```

3. **Create and activate a virtual environment**:
   - **Windows**:
     ```cmd
     python -m venv venv
     venv\Scripts\activate
     ```
   - **macOS/Linux**:
     ```bash
     python -m venv venv
     source venv/bin/activate
     ```

4. **Install the dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run Database Migrations**:
   This will set up the local SQLite database.
   ```bash
   python manage.py migrate
   ```

6. **Seed Historical Data (Optional but recommended)**:
   This script generates the past 12 months of gold price data so that your portfolio charts have historical data to display.
   ```bash
   python seed_history.py
   ```

## Running the Project

To fully experience the real-time simulation, you will need to open **two separate terminal windows** (ensure the virtual environment is activated in both).

### 1. Start the Live Market Ticker (API)
This background script acts as the price API, simulating a live, highly volatile market by updating gold prices every 5 seconds. Leave this running in the background.
```bash
python run_market.py
```

### 2. Start the Django Server
In a second terminal window, run the standard Django development server.
```bash
python manage.py runserver
```

Once both are running, open your web browser and navigate to:
[http://127.0.0.1:8000](http://127.0.0.1:8000)

As you watch the portfolio charts, you will see them animate and update in real-time as the background script generates new prices.
