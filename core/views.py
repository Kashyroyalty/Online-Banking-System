from rest_framework import generics
from django.contrib.auth import get_user_model
from .serializers import CardLimitSerializer, RegisterSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.core.exceptions import ValidationError as DjangoValidationError
from .serializers import CardSerializer
from .serializers import TransactionSerializer
from django.db import transaction as db_transaction
from .serializers import AccountSerializer
from .models import (
    Account,
    Card,
    Transaction,
    CardLimit,
    FraudAlert
)

User = get_user_model()

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer


class ProtectedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "message": "You are authenticated"
        })
    
# Create Card API
class CardCreateView(generics.CreateAPIView):
    queryset = Card.objects.all()
    serializer_class = CardSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save()


# View All Cards API
class CardListView(generics.ListAPIView):

    serializer_class = CardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Card.objects.filter(
            account__user=self.request.user
        )
    

class CardLimitCreateView(
    generics.CreateAPIView
):
    queryset = CardLimit.objects.all()
    serializer_class = CardLimitSerializer
    permission_classes = [IsAuthenticated]    
    

# Create Transaction API
class TransactionCreateView(generics.CreateAPIView):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        try:

            with db_transaction.atomic():

                transaction_obj = serializer.save()

                account = (
                    transaction_obj.card.account
                )

            return Response(
                {
                    "id": transaction_obj.id,
                    "amount": transaction_obj.amount,
                    "transaction_type":
                        transaction_obj.transaction_type,
                    "status":
                        transaction_obj.status,
                    "new_balance":
                        account.balance
                },
                status=status.HTTP_201_CREATED
            )

        except DjangoValidationError as e:

            card = serializer.validated_data.get(
                'card'
            )

            if (
                "Daily limit exceeded"
                in e.messages
            ):
                FraudAlert.objects.create(
                    card=card,
                    reason="Daily limit exceeded"
                )

            return Response(
                {
                    "error": e.messages
                },
                status=status.HTTP_400_BAD_REQUEST
            )
    
        
# View Transactions API
class TransactionListView(
    generics.ListAPIView
):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        queryset = Transaction.objects.filter(
            card__account__user=self.request.user
        )

        card_id = self.request.query_params.get(
            'card'
        )

        txn_type = self.request.query_params.get(
            'type'
        )

        if card_id:
            queryset = queryset.filter(
                card_id=card_id
            )

        if txn_type:
            queryset = queryset.filter(
                transaction_type=txn_type
            )

        return queryset.order_by(
            '-timestamp'
        )

# View Accounts API
class AccountListCreateView(
    generics.ListCreateAPIView
):
    serializer_class = AccountSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Account.objects.filter(
            user=self.request.user
        )

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user
        )


