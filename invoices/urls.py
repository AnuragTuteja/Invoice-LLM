from django.urls import path
from .views import InvoiceUploadView, InvoiceDetailView

urlpatterns = [
    path('', InvoiceUploadView.as_view(), name='invoice-upload'),
    path('<int:pk>/', InvoiceDetailView.as_view(), name='invoice-detail'),
]
