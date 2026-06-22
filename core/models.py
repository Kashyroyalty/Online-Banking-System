from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.exceptions import ValidationError
from datetime import date, timedelta
from decimal import Decimal
import random
import uuid

def generate_account_number():
    return str(uuid.uuid4().int)[:10]


class User(AbstractUser):
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.username
    
        
class Account(models.Model):
    ACCOUNT_TYPES = [
        ('savings', 'Savings'),
        ('current', 'Current'),
    ]

    user = models.ForeignKey('User', on_delete=models.CASCADE)

    account_number = models.CharField(
        max_length=20,
        unique=True,
        default=generate_account_number,
        editable=False
    )

    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )

    account_type = models.CharField(
        max_length=20,
        choices=ACCOUNT_TYPES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.account_number

class Card(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('frozen', 'Frozen'),
        ('expired', 'Expired'),
    ]
    account = models.ForeignKey(Account, on_delete=models.CASCADE)
    card_number = models.CharField(max_length=16, unique=True, blank=True)
    card_type = models.CharField(max_length=20)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active'
    )
    cvv = models.CharField(max_length=3, blank=True)
    expiry_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.card_number:
            self.card_number = self.generate_card_number()

        if not self.cvv:
            self.cvv = str(random.randint(100, 999))

        if not self.expiry_date:
            self.expiry_date = date.today() + timedelta(days=365*3)

        super().save(*args, **kwargs)

    def generate_card_number(self):
        return ''.join([str(random.randint(0, 9)) for _ in range(16)])
    
    def __str__(self):
        return self.card_number
    

class Transaction(models.Model):

    TRANSACTION_TYPE = (
        ('debit', 'Debit'),
        ('credit', 'Credit'),
    )

    STATUS = (
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    )

    card = models.ForeignKey(Card, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    transaction_type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPE
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS,
        default="PENDING"
    )

    description = models.TextField(
        blank=True,
        null=True,
        default="Transaction processed"
    )

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.amount}"

    def clean(self):

        if self.transaction_type == 'debit':

            # ❗ 1. Check if card is frozen
            if self.card.status == "frozen":
                raise ValidationError("Card is frozen")

            # ❗ 2. Get account linked to card
            account = self.card.account

            # ❗ 3. Check insufficient funds
            if account.balance < self.amount:
                raise ValidationError("Insufficient funds")

            # ❗ 4. Check card limit
            try:
                limit = CardLimit.objects.get(card=self.card)

                if (limit.daily_spent + self.amount) > limit.daily_limit:
                 raise ValidationError("Daily limit exceeded")

            except CardLimit.DoesNotExist:
                raise ValidationError("No limit set for this card")

    def save(self, *args, **kwargs):

        self.full_clean()

        account = self.card.account

        if self.transaction_type == "debit":

            account.balance -= self.amount

            limit = CardLimit.objects.get(
                card=self.card
            )

            limit.daily_spent += self.amount
            limit.monthly_spent += self.amount

            limit.save()

        elif self.transaction_type == "credit":

            account.balance += self.amount

        account.save()

        self.status = "COMPLETED"

        super().save(*args, **kwargs)



class CardLimit(models.Model):

    card = models.OneToOneField(Card, on_delete=models.CASCADE)

    daily_limit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1000.00
    )

    monthly_limit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=10000.00
    )

    daily_spent = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )

    monthly_spent = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.card.card_number} - Daily: {self.daily_limit}, Monthly: {self.monthly_limit}"

class FraudAlert(models.Model):

    card = models.ForeignKey(
        Card,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    transaction = models.ForeignKey(
        'Transaction',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    reason = models.TextField()

    is_resolved = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Fraud Alert - {self.reason}"