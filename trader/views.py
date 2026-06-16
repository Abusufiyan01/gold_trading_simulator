import uuid
import traceback
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum, Prefetch
from django.db.models.functions import TruncDate
from django.utils import timezone
from django.db import transaction

from .models import User, Price, Holding, Transaction, PriceAlert, Order, DepositPayment, WithdrawRequest
from .forms import PriceAlertForm, UserRegisterForm, ProfileUpdateForm
from .services import place_trade, get_user_realized_profit

UserModel = get_user_model()

# =====================================================
# WALLET
# =====================================================


@login_required
def wallet_add_view(request):
    if request.method == "POST":
        try:
            amount = Decimal(request.POST.get("amount", 0))

            if amount > 0:
                # Mock Razorpay Order ID for simulated gateway
                razorpay_order_id = f"sim_order_{uuid.uuid4().hex[:10]}"
                
                payment = DepositPayment.objects.create(
                    user=request.user,
                    amount=amount,
                    order_id=razorpay_order_id
                )
                
                return redirect("wallet_checkout", payment_id=payment.id)
            else:
                messages.error(request, "Invalid amount")
        except Exception as e:
            messages.error(request, f"Error initiating payment checkout: {str(e)}")

        return redirect("portfolio")

    # Fallback to the available template if trader/wallet_add.html is missing
    return render(request, "wallet/add_money.html")

@login_required
def wallet_checkout_view(request, payment_id):
    from django.conf import settings
    payment = get_object_or_404(DepositPayment, id=payment_id, user=request.user, status='pending')
    
    context = {
        'payment': payment,
        'razorpay_key_id': 'SIMULATED_KEY',
        'rp_amount': int(payment.amount * 100),
    }
    return render(request, "trader/wallet_checkout.html", context)

@csrf_exempt
def wallet_payment_callback(request):
    if request.method == "POST":
        try:
            payment_id  = request.POST.get('razorpay_payment_id', '')
            order_id    = request.POST.get('razorpay_order_id', '')
            signature   = request.POST.get('razorpay_signature', '')

            # Look up the pending payment by order id (user session may be lost on redirect)
            payment = get_object_or_404(DepositPayment, order_id=order_id, status='pending')

            # Bypass Razorpay verification for our custom simulator
            if signature != "SIMULATED_SIGNATURE":
                raise Exception("Invalid simulated signature.")

            with transaction.atomic():
                user = payment.user.__class__.objects.select_for_update().get(pk=payment.user.pk)
                user.virtual_balance += payment.amount
                user.save()

                payment.status = 'completed'
                payment.payment_id = payment_id
                payment.signature = signature
                payment.save()

                Transaction.objects.create(user=user, type="deposit", amount=payment.amount)

            messages.success(request, f"₹{payment.amount} added to your wallet successfully!")
        except Exception as e:
            messages.error(request, "Payment verification failed or was cancelled.")

    return redirect("portfolio")



@login_required
def wallet_withdraw_view(request):
    if request.method == "POST":
        try:
            amount = Decimal(request.POST.get("amount", 0))

            if amount > 0 and request.user.virtual_balance >= amount:
                # Create a pending withdrawal request
                withdraw = WithdrawRequest.objects.create(
                    user=request.user,
                    amount=amount,
                    status='pending'
                )
                return redirect("withdraw_checkout", withdraw_id=withdraw.id)
            else:
                messages.error(request, "Invalid or insufficient balance")
        except Exception:
            messages.error(request, "Invalid amount format")

        return redirect("portfolio")

    return render(request, "trader/wallet_withdraw.html")


@login_required
def withdraw_checkout_view(request, withdraw_id):
    withdraw = get_object_or_404(WithdrawRequest, id=withdraw_id, user=request.user)
    if withdraw.status != 'pending':
        return redirect("portfolio")
    
    return render(request, "trader/withdraw_checkout.html", {"withdraw": withdraw})


@csrf_exempt
@login_required
def withdraw_callback_view(request):
    if request.method == "POST":
        withdraw_id = request.POST.get("withdraw_id")
        withdraw = get_object_or_404(WithdrawRequest, id=withdraw_id, user=request.user)

        if withdraw.status == 'pending':
            with transaction.atomic():
                user = request.user.__class__.objects.select_for_update().get(pk=request.user.pk)
                
                # Double check balance in atomic transaction
                if user.virtual_balance >= withdraw.amount:
                    user.virtual_balance -= withdraw.amount
                    user.save()
                    
                    Transaction.objects.create(
                        user=user, 
                        type="withdraw", 
                        amount=-withdraw.amount,
                        details=f"Withdrawal ID: {withdraw.id}"
                    )
                    
                    withdraw.status = 'completed'
                    withdraw.save()
                    
                    messages.success(request, f"₹ {withdraw.amount} withdrawn successfully!")
                else:
                    messages.error(request, "Insufficient funds at authorization.")
        
        return redirect("portfolio")

    return redirect("portfolio")


# =====================================================
# PRICE ALERTS
# =====================================================


@login_required
def create_price_alert(request):
    form = PriceAlertForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        alert = form.save(commit=False)
        alert.user = request.user
        alert.save()

        messages.success(request, "Price alert created")
        return redirect("portfolio")

    return render(request, "trader/create_alert.html", {"form": form})


# =====================================================
# API
# =====================================================


def api_latest_price(request):
    price = Price.objects.order_by("-timestamp").first()

    if price:
        return JsonResponse(
            {
                "price_24k": float(price.price_24k),
                "price_22k": float(price.price_22k),
                "timestamp": price.timestamp.strftime("%H:%M:%S"),  # ✅ ADD THIS
            }
        )

    return JsonResponse({"error": "No data"})


def api_price_history(request):
    chart_range = request.GET.get('range', 'realtime')
    
    if chart_range == 'monthly':
        from django.db.models.functions import TruncMonth
        from django.db.models import Avg
        
        # Aggregate price points by month
        monthly_data = list(Price.objects.annotate(month=TruncMonth('timestamp')) \
                           .values('month') \
                           .annotate(avg_24=Avg('price_24k'), avg_22=Avg('price_22k')) \
                           .order_by('month'))

        labels = []
        price_24k = []
        price_22k = []
        
        for entry in monthly_data[-12:]: # Show last 12 months
            labels.append(entry['month'].strftime("%b %Y"))
            price_24k.append(float(entry['avg_24']))
            price_22k.append(float(entry['avg_22']))
            
        return JsonResponse({
            "labels": labels, 
            "price_24k": price_24k, 
            "price_22k": price_22k
        })

    # Default Real-Time Logic (Last 30 ticks)
    prices = list(Price.objects.order_by("-timestamp")[:30])
    prices.reverse()

    labels = []
    price_24k = []
    price_22k = []

    for p in prices:
        labels.append(p.timestamp.strftime("%H:%M:%S"))
        price_24k.append(float(p.price_24k))
        price_22k.append(float(p.price_22k))

    return JsonResponse(
        {"labels": labels, "price_24k": price_24k, "price_22k": price_22k}
    )


# =====================================================
# ADMIN VIEWS
# =====================================================


@staff_member_required(login_url="admin_login")
def admin_price_control_view(request):
    latest_price = Price.objects.order_by("-timestamp").first()
    previous_price = Price.objects.order_by("-timestamp")[1:2].first()

    if request.method == "POST":
        try:
            price_24k = Decimal(request.POST.get("price_24k"))
            price_22k = Decimal(request.POST.get("price_22k"))

            if price_24k <= 0 or price_22k <= 0:
                raise ValueError

            Price.objects.create(price_24k=price_24k, price_22k=price_22k)

            messages.success(request, "Gold prices updated successfully")
            return redirect("admin_prices")

        except Exception:
            messages.error(request, "Invalid price values")

    change_24k = None
    change_22k = None

    if latest_price and previous_price:
        change_24k = latest_price.price_24k - previous_price.price_24k
        change_22k = latest_price.price_22k - previous_price.price_22k

    price_history = Price.objects.order_by("-timestamp")[:20]

    return render(
        request,
        "admin/price_control.html",
        {
            "latest_price": latest_price,
            "change_24k": change_24k,
            "change_22k": change_22k,
            "change_24k_abs": abs(change_24k) if change_24k is not None else 0,
            "change_22k_abs": abs(change_22k) if change_22k is not None else 0,
            "price_history": price_history,
        },
    )


@staff_member_required(login_url="admin_login")
def admin_trades_view(request):
    trades = Order.objects.select_related("user").order_by("-created_at")
    return render(request, "admin/trades.html", {"trades": trades})


@staff_member_required(login_url="admin_login")
def admin_analytics_view(request):
    trades = (
        Order.objects.annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(total=Sum("amount"))
        .order_by("day")
    )

    labels = []
    values = []

    for t in trades:
        if t["day"]:
            labels.append(t["day"].strftime("%d %b"))
            values.append(float(t["total"]))

    return render(request, "admin/analytics.html", {"labels": labels, "values": values})


def admin_login_view(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("admin_dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user and user.is_staff:
            login(request, user)
            return redirect("admin_dashboard")

        messages.error(request, "Invalid admin credentials")

    return render(request, "admin/login.html")


def admin_logout_view(request):
    logout(request)
    return redirect("admin_login")


@staff_member_required(login_url="admin_login")
def admin_dashboard_view(request):
    today = timezone.now().date()

    latest_price = Price.objects.order_by("-timestamp").first()
    previous_price = Price.objects.order_by("-timestamp")[1:2].first()

    gold_change_24k = None
    gold_change_22k = None

    if latest_price and previous_price:
        gold_change_24k = latest_price.price_24k - previous_price.price_24k
        gold_change_22k = latest_price.price_22k - previous_price.price_22k

    context = {
        "total_users": UserModel.objects.count(),
        "total_trades": Order.objects.count(),
        "total_wallet_balance": UserModel.objects.aggregate(
            total=Sum("virtual_balance")
        )["total"]
        or 0,
        "todays_trades": Order.objects.filter(created_at__date=today).count(),
        "latest_price": latest_price,
        "gold_change_24k": gold_change_24k,
        "gold_change_22k": gold_change_22k,
        "gold_change_24k_abs": abs(gold_change_24k) if gold_change_24k is not None else 0,
        "gold_change_22k_abs": abs(gold_change_22k) if gold_change_22k is not None else 0,
    }

    return render(request, "admin/dashboard.html", context)


@staff_member_required(login_url="admin_login")
def admin_users_view(request):
    users = UserModel.objects.all().order_by("-date_joined")
    return render(request, "admin/users.html", {"users": users})


@staff_member_required(login_url="admin_login")
def admin_toggle_user_view(request, user_id):
    user = get_object_or_404(UserModel, id=user_id)

    if user != request.user:
        user.is_active = not user.is_active
        user.save()

    return redirect("admin_users")


# =====================================================
# TRADER AUTH
# =====================================================


def trader_login_view(request):
    if request.user.is_authenticated:
        return redirect("portfolio")

    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.get_user()

        if user.is_staff:
            messages.error(request, "Admins must login from Admin Panel.")
        else:
            login(request, user)
            return redirect("portfolio")

    return render(request, "registration/login.html", {"form": form})


@login_required
def trader_logout_view(request):
    logout(request)
    return redirect("trader_login")


def register_view(request):
    form = UserRegisterForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Account created successfully. Please login.")
        return redirect("trader_login")

    return render(request, "registration/register.html", {"form": form})


# =====================================================
# TRADER CORE
# =====================================================


def home_view(request):
    if not request.user.is_authenticated:
        return redirect("trader_login")

    return redirect("portfolio")


@login_required
def trade_view(request):
    user = request.user
    
    if request.method == "POST":
        try:
            place_trade(
                user,
                request.POST.get("type"),
                int(request.POST.get("karat")),
                Decimal(request.POST.get("quantity")),
            )

            messages.success(request, f"Gold Order successfully executed on {request.POST.get('type').upper()} side.")
            return redirect("portfolio")

        except Exception as e:
            messages.error(request, str(e))

    # Fetch User Assets for terminal sidebar
    holdings = Holding.objects.filter(user=user, total_grams__gt=0)
    
    return render(request, "trader/trade.html", {
        "price": Price.objects.order_by("-timestamp").first(),
        "wallet_balance": user.virtual_balance,
        "holdings": holdings
    })



@login_required
def portfolio_view(request):
    user = request.user

    # ================= ASSETS & HOLDINGS =================
    holdings = list(Holding.objects.filter(user=user, total_grams__gt=0))
    latest_price = Price.objects.order_by("-timestamp").first()

    total_invested = Decimal("0")
    current_value = Decimal("0")

    for h in holdings:
        invested = h.total_grams * h.avg_price_per_gram
        total_invested += invested

        if latest_price:
            price = latest_price.price_24k if h.karat == 24 else latest_price.price_22k
            holding_value = h.total_grams * price
            current_value += holding_value
            h.current_value = holding_value
            h.invested_value = invested
            h.profit_loss = holding_value - invested
        else:
            h.current_value = Decimal("0")
            h.profit_loss = Decimal("0")

    profit_loss = round(current_value - total_invested, 2)

    # ================= UNIFIED TRANSACTION FETCH =================
    # Optimize by fetching orders once for all display needs
    all_orders = Order.objects.filter(user=user).order_by("-created_at")
    total_trades = all_orders.count()

    # ================= TREND ANALYTICS =================
    # We use a reversed list to calculate the historical trend from oldest to newest
    labels = []
    values = []
    running_total = 0.0

    for t in reversed(all_orders):
        if t.type == "buy":
            running_total += float(t.amount)
        elif t.type == "sell":
            running_total -= float(t.amount)
            if running_total < 0: running_total = 0
            
        labels.append(t.created_at.strftime("%d %b"))
        values.append(running_total)

    # ================= ALERTS =================
    alerts = PriceAlert.objects.filter(user=user, is_triggered=True)
    active_alerts = PriceAlert.objects.filter(user=user, is_triggered=False)

    # ================= ALLOCATION DATA (FOR CHART) =================
    grams_24k = sum(float(h.total_grams) for h in holdings if h.karat == 24)
    grams_22k = sum(float(h.total_grams) for h in holdings if h.karat == 22)

    # ================= REALIZED PROFIT (TRADE-BY-TRADE) =================
    total_realized_profit = get_user_realized_profit(user)


    total_net_worth = user.virtual_balance + current_value
    overall_profit = total_realized_profit # Now strictly follows individual trade wins/losses

    return render(request, "trader/portfolio.html", {
        "holdings": holdings,
        "total_invested": total_invested,
        "current_value": current_value,
        "profit_loss": profit_loss,
        "overall_profit": overall_profit,  # New Metric
        "wallet_balance": user.virtual_balance,
        "total_net_worth": total_net_worth,
        "transactions": all_orders[:10], # recent 10 transactions
        "total_trades": total_trades,
        "labels": labels,
        "values": values,
        "alerts": alerts,
        "active_alerts": active_alerts,
        "grams_24k": grams_24k,
        "grams_22k": grams_22k,
    })



# =====================================================
# PROFILE
# =====================================================


@login_required
def profile_view(request):
    user = request.user
    
    # Calculate simple stats
    trade_count = user.order_set.count()
    
    # Account status logic (Bank-like)
    balance = float(user.virtual_balance)
    if balance >= 500000:
        status = "Elite Platinum"
        status_color = "#E5C354"
    elif balance >= 50000:
        status = "Premium Gold"
        status_color = "#C9A227"
    else:
        status = "Standard Personal"
        status_color = "#9CA3AF"
        
    return render(request, "trader/profile.html", {
        "trade_count": trade_count,
        "account_status": status,
        "status_color": status_color
    })


@login_required
def profile_edit_view(request):
    form = ProfileUpdateForm(
        request.POST or None, request.FILES or None, instance=request.user
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated successfully")
        return redirect("profile")

    return render(request, "trader/profile_edit.html", {"form": form})

@login_required
def leaderboard_view(request):
    """
    Ranks the top users based on their Total Realized Profit:
    Profit = Sum of (Sell Amount - Cost Basis) for all closed trades
    """
    all_users = User.objects.filter(is_staff=False, is_active=True)
    leaderboard_data = []

    for user in all_users:
        # Calculate realized profit using the service
        realized_profit = get_user_realized_profit(user)
        
        leaderboard_data.append({
            'username': user.username,
            'full_name': user.full_name or user.username,
            'profile_image': user.profile_image.url if user.profile_image else None,
            'profit': realized_profit,
            'is_self': user == request.user
        })

    # Sort by profit descending
    leaderboard_data.sort(key=lambda x: x['profit'], reverse=True)

    # Calculate total cumulative profit across the network
    total_network_profit = sum(x['profit'] for x in leaderboard_data)

    # Take top 100 entries
    top_leaders = leaderboard_data[:100]
    
    # Find current user's rank
    user_rank = None
    for i, entry in enumerate(leaderboard_data):
        if entry['is_self']:
            user_rank = i + 1
            break

    return render(request, "trader/leaderboard.html", {
        "leaders": top_leaders,
        "user_rank": user_rank,
        "total_players": len(leaderboard_data),
        "total_network_profit": total_network_profit
    })

