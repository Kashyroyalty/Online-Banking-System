from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Transaction

@receiver(post_save, sender=Transaction)
def handle_transaction(sender, instance, created, **kwargs):
    # Balance updates are handled in TransactionCreateView to ensure atomicity.
    # Signals can be used here for non-critical side effects like notifications.
    pass