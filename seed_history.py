import os
import django
import random
from datetime import datetime, timedelta
from decimal import Decimal

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gold_trading.settings')
django.setup()

from trader.models import Price

def seed_price_history():
    print("Seeding historical gold prices for the last 12 months...")
    
    # Starting base prices
    price_24 = Decimal("12500.00")
    price_22 = Decimal("11400.00")
    
    current_time = datetime.now()
    
    # We'll create one price point for each of the last 12 months
    for i in range(12, 0, -1):
        month_date = current_time - timedelta(days=30 * i)
        
        # Add some random walk to the price
        price_24 += Decimal(random.uniform(-200, 500))
        price_22 = (price_24 * Decimal("0.916")).quantize(Decimal("0.01"))
        
        # Create the price record
        p = Price.objects.create(
            price_24k=price_24.quantize(Decimal("0.01")),
            price_22k=price_22.quantize(Decimal("0.01"))
        )
        
        # Force the timestamp to the past (bypassing auto_now_add)
        Price.objects.filter(id=p.id).update(timestamp=month_date)
        
        print(f"Generated data for {month_date.strftime('%B %Y')}: INR {price_24}")

    print("\nSuccess! Historical data seeded.")

if __name__ == "__main__":
    seed_price_history()
