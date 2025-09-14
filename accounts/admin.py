from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, OTP


class CustomUserAdmin(UserAdmin):
    """Admin interface for CustomUser model"""
    list_display = ('email', 'full_name', 'is_driver', 'is_admin', 'is_approved', 'date_joined')
    list_filter = ('is_driver', 'is_admin', 'is_approved', 'gender', 'date_joined')
    search_fields = ('email', 'full_name', 'phone_number', 'national_id')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined', 'last_login')
    
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': (
            'full_name', 'birth_date', 'gender', 'address', 'phone_number',
            'national_id', 'license_number', 'vehicle_number', 'additional_info',
            'profile_picture'
        )}),
        ('Permissions', {'fields': ('is_approved', 'is_driver', 'is_admin')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'password1', 'password2', 'full_name', 'birth_date', 
                'gender', 'address', 'phone_number', 'national_id', 'license_number', 
                'vehicle_number', 'is_approved', 'is_driver', 'is_admin'
            ),
        }),
    )
    
    # Remove filter_horizontal since we don't have groups/user_permissions
    filter_horizontal = ()


class OTPAdmin(admin.ModelAdmin):
    """Admin interface for OTP model"""
    list_display = ('email', 'otp', 'created_at')
    search_fields = ('email',)
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(OTP, OTPAdmin)