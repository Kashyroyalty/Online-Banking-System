from django.contrib import admin
from .models import User, Account,Card,Transaction,CardLimit,FraudAlert

admin.site.register(User)
admin.site.register(Account)
admin.site.register(Card)
admin.site.register(Transaction)
admin.site.register(CardLimit)
admin.site.register(FraudAlert)
