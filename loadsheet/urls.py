from django.urls import path
from .views import (
    LoadSheetListView, LoadSheetDetailView,
    LoadSheetTaskView, LoadSheetTaskDetailView,
    LoadSheetFooterUpdateView, load_sheet_detail_view
)

urlpatterns = [
    path('', LoadSheetListView.as_view(), name='loadsheet-list'),
    path('<uuid:pk>/', LoadSheetDetailView.as_view(), name='loadsheet-detail'),
    path('<uuid:loadsheet_id>/tasks/', LoadSheetTaskView.as_view(), name='loadsheet-tasks'),
    path('tasks/<uuid:task_id>/', LoadSheetTaskDetailView.as_view(), name='loadsheet-task-detail'),
    path('loadsheet/<str:loadsheet_id>/footer/', LoadSheetFooterUpdateView.as_view(), name='loadsheet-footer'),
    path('loadsheet/<str:loadsheet_id>/detail/', load_sheet_detail_view, name='loadsheet-detail'),
]