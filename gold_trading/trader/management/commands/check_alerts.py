from django.core.management.base import BaseCommand
from trader.models import Price, PriceAlert

class Command(BaseCommand):
    help = "Check and trigger price alerts"

    def handle(self, *args, **kwargs):

        latest_price = Price.objects.order_by('-timestamp').first()

        if not latest_price:
            return

        alerts = PriceAlert.objects.filter(is_triggered=False)

        for alert in alerts:

            price = latest_price.price_24k if alert.karat == 24 else latest_price.price_22k

            if alert.condition == "above" and price >= alert.target_price:
                alert.is_triggered = True
                alert.save()

            elif alert.condition == "below" and price <= alert.target_price:
                alert.is_triggered = True
                alert.save()