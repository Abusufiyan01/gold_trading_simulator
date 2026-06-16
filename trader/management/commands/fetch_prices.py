"""
Management Command: fetch_prices
Simulates real-time gold price movements using a Random Walk.

Why? 
For a fast 5-minute college presentation, real gold prices don't move fast enough to show off 
your glowing auto-refreshing charts. This module fakes a highly active trading market 
by randomly shifting the price up or down every time it's run, so the chart looks alive!
"""

from django.core.management.base import BaseCommand
from trader.models import Price
from decimal import Decimal
import random

class Command(BaseCommand):
    help = "Generate simulated live gold price for demo purposes"

    def handle(self, *args, **kwargs):
        # Determine the last price as a baseline
        last_price = Price.objects.first()
        
        if last_price:
            base_24k = float(last_price.price_24k)
        else:
            base_24k = 15093.00  # Default starting price (INR/gram) as of April 3, 2026
            
        # Simulate a highly volatile market fluctuation between -25 INR and +25 INR
        movement = random.uniform(-25.0, 25.0)
        
        new_24k = Decimal(str(round(base_24k + movement, 2)))
        new_22k = Decimal(str(round(float(new_24k) * (22/24), 2)))
        
        Price.objects.create(price_24k=new_24k, price_22k=new_22k)
        
        self.stdout.write(
            self.style.SUCCESS(
                f"✅ Live Demo Market Tick → 24K: ₹{new_24k}/g | 22K: ₹{new_22k}/g"
            )
        )
