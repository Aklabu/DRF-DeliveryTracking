from django.urls import path
from .views import (
    DriverRegistrationView, AdminRegistrationView, LoginView, LogoutView,
    ChangePasswordView, ForgotPasswordView, ResetPasswordView, UserProfileView
)
from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns = [
    path('register/', DriverRegistrationView.as_view(), name='driver-register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('password/change/', ChangePasswordView.as_view(), name='change-password'),
    path('password/forgot/', ForgotPasswordView.as_view(), name='forgot-password'),
    path('password/reset/', ResetPasswordView.as_view(), name='reset-password'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    # path('admin/register/', AdminRegistrationView.as_view(), name='admin-register'),
]