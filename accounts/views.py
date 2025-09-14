from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login, logout
from .models import CustomUser, OTP
from .serializers import (
    DriverRegistrationSerializer, AdminRegistrationSerializer, LoginSerializer,
    ChangePasswordSerializer, ForgotPasswordSerializer, ResetPasswordSerializer,
    UserProfileSerializer
)


class APIResponse:
    """Helper class for consistent API responses"""
    
    @staticmethod
    def success(message, data=None, status_code=status.HTTP_200_OK):
        """Return a success response"""
        response = {
            "status": "success",
            "message": message,
            "data": data or {}
        }
        return Response(response, status=status_code)
    
    @staticmethod
    def error(message, data=None, status_code=status.HTTP_400_BAD_REQUEST):
        """Return an error response"""
        response = {
            "status": "error",
            "message": message,
            "data": data or {}
        }
        return Response(response, status=status_code)


class DriverRegistrationView(APIView):
    """View for driver registration"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Register a new driver"""
        serializer = DriverRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return APIResponse.success(
                "Driver registered successfully. Please wait for admin approval.",
                {"user_id": user.id},
                status.HTTP_201_CREATED
            )
        return APIResponse.error("Registration failed", serializer.errors)


class AdminRegistrationView(APIView):
    """View for admin registration (admin only)"""
    permission_classes = [IsAdminUser]
    
    def post(self, request):
        """Register a new admin"""
        serializer = AdminRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return APIResponse.success(
                "Admin registered successfully.",
                {"user_id": user.id},
                status.HTTP_201_CREATED
            )
        return APIResponse.error("Registration failed", serializer.errors)


class LoginView(APIView):
    """View for user login"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Authenticate user and return JWT tokens"""
        serializer = LoginSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = serializer.validated_data['user']
            login(request, user)
            
            refresh = RefreshToken.for_user(user)
            return APIResponse.success(
                "Login successful",
                {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh)
                }
            )
        return APIResponse.error("Login failed", serializer.errors)


class LogoutView(APIView):
    """View for user logout"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Logout user"""
        try:
            logout(request)
            return APIResponse.success("Logout successful")
        except Exception as e:
            return APIResponse.error("Logout failed", str(e))


class ChangePasswordView(APIView):
    """View for changing password"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Change user password"""
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            
            # Check old password
            if not user.check_password(serializer.validated_data['old_password']):
                return APIResponse.error("Old password is incorrect")
            
            # Set new password
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            return APIResponse.success("Password changed successfully")
        return APIResponse.error("Password change failed", serializer.errors)


class ForgotPasswordView(APIView):
    """View for forgot password"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Send OTP for password reset"""
        serializer = ForgotPasswordSerializer(data=request.data)
        if serializer.is_valid():
            otp = serializer.create_otp()
            # In production, send OTP via email/SMS
            return APIResponse.success("OTP sent successfully")
        return APIResponse.error("Failed to send OTP", serializer.errors)


class ResetPasswordView(APIView):
    """View for resetting password with OTP"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """Reset password using OTP"""
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            new_password = serializer.validated_data['new_password']
            
            try:
                user = CustomUser.objects.get(email=email)
                user.set_password(new_password)
                user.save()
                
                # Delete used OTP
                OTP.objects.filter(email=email).delete()
                
                return APIResponse.success("Password reset successfully")
            except CustomUser.DoesNotExist:
                return APIResponse.error("User not found")
        return APIResponse.error("Password reset failed", serializer.errors)


class UserProfileView(APIView):
    """View for user profile management"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get user profile"""
        serializer = UserProfileSerializer(request.user)
        return APIResponse.success("Profile retrieved successfully", serializer.data)
    
    def patch(self, request):
        """Update user profile"""
        serializer = UserProfileSerializer(
            request.user, 
            data=request.data, 
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Profile updated successfully", serializer.data)
        return APIResponse.error("Profile update failed", serializer.errors)