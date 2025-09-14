from django.urls import path
from .views import (
    CompanyListView, CompanyDetailView,
    WarehouseListView, WarehouseDetailView
)

urlpatterns = [
    path('companies/', CompanyListView.as_view(), name='company-list'),
    path('companies/<uuid:pk>/', CompanyDetailView.as_view(), name='company-detail'),
    path('warehouses/', WarehouseListView.as_view(), name='warehouse-list'),
    path('warehouses/<uuid:pk>/', WarehouseDetailView.as_view(), name='warehouse-detail'),
]