from django.urls import path
from .views import (
    CurrentOrdersView, CurrentOrderDetailView, UpdateCurrentOrderView,
    AddTaskView, UpdateTaskView, UpdateTaskStatusView,
    OrderHistoryView, OrderHistoryDetailView
)

urlpatterns = [
    path('current/', CurrentOrdersView.as_view(), name='current-orders'),
    path('current/<str:loadsheet_id>/', CurrentOrderDetailView.as_view(), name='current-order-detail'),
    path('current/<str:loadsheet_id>/update/', UpdateCurrentOrderView.as_view(), name='update-current-order'),
    path('current/<str:loadsheet_id>/add-tasks/', AddTaskView.as_view(), name='add-task'),
    path('current/tasks/<str:task_id>/', UpdateTaskView.as_view(), name='update-task'),
    # path('current/tasks/<str:task_id>/status/', UpdateTaskStatusView.as_view(), name='update-task-status'),
    path('history/', OrderHistoryView.as_view(), name='order-history'),
    path('history/<str:loadsheet_id>/', OrderHistoryDetailView.as_view(), name='order-history-detail'),
]