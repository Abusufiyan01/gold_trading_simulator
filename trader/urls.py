from django.urls import path
from . import views

urlpatterns = [

    # =========================
    # PUBLIC / HOME
    # =========================
    path('', views.home_view, name='home'),

    # =========================
    # AUTH – TRADER
    # =========================
    path('login/', views.trader_login_view, name='trader_login'),
    path('logout/', views.trader_logout_view, name='trader_logout'),
    path('register/', views.register_view, name='register'),

    # =========================
    # TRADER CORE
    # =========================
    path('trade/', views.trade_view, name='trade'),
    path('portfolio/', views.portfolio_view, name='portfolio'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),

    # =========================
    # WALLET
    # =========================
    path('wallet/add/', views.wallet_add_view, name='wallet_add'),
    path('wallet/withdraw/', views.wallet_withdraw_view, name='wallet_withdraw'),
    path('wallet/withdraw/checkout/<int:withdraw_id>/', views.withdraw_checkout_view, name='withdraw_checkout'),
    path('wallet/withdraw/callback/', views.withdraw_callback_view, name='withdraw_callback'),
    path('wallet/checkout/<int:payment_id>/', views.wallet_checkout_view, name='wallet_checkout'),
    path('wallet/payment-callback/', views.wallet_payment_callback, name='wallet_payment_callback'),

    # =========================
    # PRICE ALERTS
    # =========================
    path('alerts/create/', views.create_price_alert, name='create_price_alert'),

    # =========================
    # PROFILE ✅ FIXED
    # =========================
path('profile/', views.profile_view, name='profile'),
path('profile/edit/', views.profile_edit_view, name='profile_edit'),    # =========================
    # API
    # =========================
    path('api/price/', views.api_latest_price, name='api_latest_price'),
    path('api/price-history/', views.api_price_history, name='api_price_history'),

    # =========================
    # CUSTOM ADMIN PANEL
    # =========================
    path('admin/login/', views.admin_login_view, name='admin_login'),
    path('admin/logout/', views.admin_logout_view, name='admin_logout'),
    path('admin/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('admin/users/', views.admin_users_view, name='admin_users'),
    path('admin/users/toggle/<int:user_id>/', views.admin_toggle_user_view, name='admin_toggle_user'),
    path('admin/prices/', views.admin_price_control_view, name='admin_prices'),
    path('admin/trades/', views.admin_trades_view, name='admin_trades'),
    path('admin/analytics/', views.admin_analytics_view, name='admin_analytics'),
]