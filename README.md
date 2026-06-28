# Gold Trading Simulator

A Django-based Gold Trading Simulator project.

## Setup

1. Clone the repository.
2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate  # on Windows use: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   cd gold_trading
   pip install -r requirements.txt
   ```
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Run the server:
   ```bash
   python manage.py runserver
   ```
