from django.contrib.auth.models import AbstractUser
from django.db import models
from decimal import Decimal


# =========================
# Custom User Model
# =========================
class User(AbstractUser):

    GENDER_CHOICES = (
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    )

    # Profile fields
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    contact_no = models.CharField(max_length=15)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    date_of_birth = models.DateField(null=True, blank=True)

    # Profile image
    profile_image = models.ImageField(
        upload_to='profile_images/',
        null=True,
        blank=True
    )

    # Trading-related field
    virtual_balance = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00")
    )

    def __str__(self):
        return self.username


# =========================
# Gold Price Model
# =========================
class Price(models.Model):
    timestamp = models.DateTimeField(auto_now_add=True)
    price_24k = models.DecimalField(max_digits=12, decimal_places=4)
    price_22k = models.DecimalField(max_digits=12, decimal_places=4)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"Gold Price @ {self.timestamp}"


# =========================
# Holdings Model
# =========================
class Holding(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    karat = models.PositiveSmallIntegerField(
        choices=((24, '24K'), (22, '22K'))
    )
    total_grams = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        default=Decimal("0.0000")
    )
    avg_price_per_gram = models.DecimalField(
        max_digits=12,
        decimal_places=4,
        default=Decimal("0.0000")
    )

    class Meta:
        unique_together = ('user', 'karat')

    def __str__(self):
        return f"{self.user.username} - {self.karat}K"


# =========================
# Order Model
# =========================
class Order(models.Model):

    TYPE_CHOICES = (
        ('buy', 'Buy'),
        ('sell', 'Sell'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    karat = models.PositiveSmallIntegerField()
    quantity_grams = models.DecimalField(max_digits=12, decimal_places=4)
    price_per_gram = models.DecimalField(max_digits=12, decimal_places=4)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    fees = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.type.upper()} {self.karat}K"


# =========================
# Transaction Model
# =========================
class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    type = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    details = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.type}"


# =========================
# Price Alert Model
# =========================
class PriceAlert(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    karat = models.PositiveSmallIntegerField(
        choices=((24, '24K'), (22, '22K'))
    )
    target_price = models.DecimalField(max_digits=10, decimal_places=2)
    condition = models.CharField(
        max_length=10,
        choices=(('above', 'Above'), ('below', 'Below'))
    )
    is_triggered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.karat}K {self.condition} {self.target_price}"


# =========================
# Razorpay Payment Model
# =========================
class DepositPayment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order_id = models.CharField(max_length=100, unique=True)
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    signature = models.CharField(max_length=200, blank=True, null=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.status}"

# =========================
# Withdraw Request Model
# =========================
class WithdrawRequest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    bank_details = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.status}"
