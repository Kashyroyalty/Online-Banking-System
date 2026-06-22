from django.urls import path
from .views import CardLimitCreateView, RegisterView
from .views import ProtectedView
from .views import (
    CardCreateView,
    CardListView,
    TransactionCreateView,
    TransactionListView,
    AccountListCreateView
    )
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),

    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),

    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('protected/', ProtectedView.as_view(), name='protected'),

    path('cards/create/', CardCreateView.as_view(), name='create-card'),

    path('cards/', CardListView.as_view(), name='view-cards'),

    path('transactions/create/', TransactionCreateView.as_view(), name='create-transaction'),

    path('transactions/', TransactionListView.as_view(), name='view-transactions'),

    path('accounts/', AccountListCreateView.as_view(), name='view-accounts'),

    path('card-limits/create/',CardLimitCreateView.as_view(),name='create-card-limit'),

]