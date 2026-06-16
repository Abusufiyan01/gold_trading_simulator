from decimal import Decimal, ROUND_DOWN
from django.db import transaction
from .models import Price, Holding, Order, Transaction

FEE_PERCENT = Decimal('0.005')
FEE_FIXED = Decimal('10.00')

def get_latest_price(karat):
    p = Price.objects.first()
    if not p:
        raise ValueError("No price data available")
    return p.price_24k if karat == 24 else p.price_22k

@transaction.atomic
def place_trade(user, trade_type, karat, qty):

    price = get_latest_price(karat)
    trade_amount = (price * qty).quantize(Decimal("0.01"))
    fees = (trade_amount * FEE_PERCENT + FEE_FIXED).quantize(Decimal("0.01"))

    user = user.__class__.objects.select_for_update().get(pk=user.pk)

    if trade_type == "buy":
        total_cost = trade_amount + fees
        if user.virtual_balance < total_cost:
            raise ValueError("Not enough balance")

        user.virtual_balance -= total_cost
        user.save()

        holding, _ = Holding.objects.get_or_create(user=user, karat=karat)
        holding = Holding.objects.select_for_update().get(pk=holding.pk)

        old_value = holding.total_grams * holding.avg_price_per_gram
        new_total = holding.total_grams + qty
        new_avg = (old_value + trade_amount) / new_total

        holding.total_grams = new_total
        holding.avg_price_per_gram = new_avg
        holding.save()

        Transaction.objects.create(user=user, type="buy", amount=-total_cost)
        Order.objects.create(user=user, type="buy", karat=karat,
                             quantity_grams=qty, price_per_gram=price,
                             amount=trade_amount, fees=fees)

    elif trade_type == "sell":
        holding = Holding.objects.select_for_update().filter(user=user, karat=karat).first()
        if not holding or holding.total_grams < qty:
            raise ValueError("Not enough gold")

        proceeds = trade_amount - fees
        user.virtual_balance += proceeds
        user.save()

        holding.total_grams -= qty
        if holding.total_grams == 0:
            holding.avg_price_per_gram = 0
        holding.save()

        Transaction.objects.create(user=user, type="sell", amount=proceeds)
        Order.objects.create(user=user, type="sell", karat=karat,
                             quantity_grams=qty, price_per_gram=price,
                             amount=trade_amount, fees=fees)

def get_user_realized_profit(user):
    """
    Calculates total profit/loss from all closed (sold) positions using 
    weighted average cost tracking.
    """
    total_realized_profit = Decimal("0")
    inventory = {
        24: {'qty': Decimal("0"), 'cost': Decimal("0")},
        22: {'qty': Decimal("0"), 'cost': Decimal("0")}
    }
    
    # Process orders chronologically to determine profit on each sell
    all_user_orders = Order.objects.filter(user=user).order_by('created_at')
    for o in all_user_orders:
        k = o.karat
        if o.type == 'buy':
            inventory[k]['qty'] += o.quantity_grams
            inventory[k]['cost'] += o.amount # Gross cost (price * qty)
        elif o.type == 'sell':
            if inventory[k]['qty'] > 0:
                # Calculate what the sold portion originally cost us
                avg_cost_at_time = inventory[k]['cost'] / inventory[k]['qty']
                cost_of_sold_parts = avg_cost_at_time * o.quantity_grams
                
                # Realized Profit = Sell Amount - Original Cost
                trade_profit = o.amount - cost_of_sold_parts
                total_realized_profit += trade_profit
                
                # Update inventory subtraction
                inventory[k]['qty'] -= o.quantity_grams
                inventory[k]['cost'] -= cost_of_sold_parts
                
                # Precision safeguard for floating point noise
                if inventory[k]['qty'] <= 0:
                    inventory[k]['qty'] = Decimal("0")
                    inventory[k]['cost'] = Decimal("0")
    
    return total_realized_profit
