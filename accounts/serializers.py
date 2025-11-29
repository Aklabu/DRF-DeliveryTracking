from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import CustomUser, OTP
from django.core.mail import send_mail
from django.conf import settings
import random


class DriverRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for driver registration"""
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = CustomUser
        fields = [
            'email', 'password', 'confirm_password', 'full_name', 'birth_date', 
            'gender', 'address', 'phone_number', 'national_id', 'license_number', 
            'vehicle_number', 'additional_info', 'profile_picture'
        ]
    
    def validate(self, attrs):
        """Validate that passwords match"""
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        """Create a new driver user"""
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        user = CustomUser.objects.create_user(
            password=password,
            **validated_data
        )
        return user


class AdminRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for admin registration"""
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = CustomUser
        fields = ['email', 'password', 'confirm_password']
    
    def validate(self, attrs):
        """Validate that passwords match"""
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        """Create a new admin user"""
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        user = CustomUser.objects.create_user(
            password=password,
            is_admin=True,
            is_driver=False,
            is_approved=True,
            **validated_data
        )
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        """Validate user credentials"""
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            user = authenticate(request=self.context.get('request'), 
                               email=email, password=password)
            
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            
            if not user.is_approved:
<<<<<<< HEAD
                raise serializers.ValidationError('Nedd account approval')
=======
                raise serializers.ValidationError('Need Account Approval')
>>>>>>> 442a021afc08b3a9afac26bb55d14807aa9c84ed
                
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Email and password are required')


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for changing password"""
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
    confirm_password = serializers.CharField(required=True)
    
    def validate(self, attrs):
        """Validate password change"""
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        return attrs


class ForgotPasswordSerializer(serializers.Serializer):
    """Serializer for forgot password"""
    email = serializers.EmailField(required=True)
    
    def validate_email(self, value):
        """Validate that email exists"""
        if not CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return value
    
    def create_otp(self):
        """Create OTP for password reset and send email"""
        email = self.validated_data['email']
        otp = str(random.randint(1000, 9999))
        
        # Delete any existing OTPs for this email
        OTP.objects.filter(email=email).delete()
        
        # Create new OTP
        OTP.objects.create(email=email, otp=otp)
        
        # Send OTP via email
        self.send_otp_email(email, otp)
        
        return otp
    
    def send_otp_email(self, email, otp):
        """Send OTP email to user without HTML"""
        subject = 'Password Reset OTP'
        
        # Plain text email message
        message = f"""
Hello,

Your password reset OTP is: {otp}
Enter this code to reset your password. This code will expire shortly. If you didn't request this, please ignore this email.

Best regards,
Movingwyze

---
This is an automated message. Please do not reply to this email.
"""
        
        try:
            send_mail(
                subject=subject,
                message=message.strip(),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            print(f"OTP email sent to {email}")
        except Exception as e:
            print(f"Failed to send email to {email}: {str(e)}")
            # You can choose to handle this error differently
            raise serializers.ValidationError("Failed to send OTP email. Please try again later.")


class ResetPasswordSerializer(serializers.Serializer):
    """Serializer for resetting password"""
    email = serializers.EmailField(required=True)
    otp = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)
    confirm_password = serializers.CharField(required=True)
    
    def validate(self, attrs):
        """Validate reset password data"""
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError({"new_password": "Password fields didn't match."})
        
        # Verify OTP
        try:
            otp_obj = OTP.objects.get(email=attrs['email'], otp=attrs['otp'])
            # Check if OTP is not expired (e.g., within 10 minutes)
            # Implementation depends on your requirements
        except OTP.DoesNotExist:
            raise serializers.ValidationError({"otp": "Invalid OTP."})
        
        return attrs


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer for user profile"""
    class Meta:
        model = CustomUser
        fields = [
            'email', 'full_name', 'birth_date', 'gender', 'address', 'phone_number', 
            'national_id', 'license_number', 'vehicle_number', 'additional_info', 
            'profile_picture', 'is_approved'
        ]
        read_only_fields = ['is_approved']
