from django.urls import path
from .views import TrackingSearchView

urlpatterns = [
    path('search/', TrackingSearchView.as_view(), name='tracking-search'),
]