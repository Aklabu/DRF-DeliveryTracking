from django.contrib import admin
from .models import Company, Warehouse
from django.contrib import admin

admin.site.site_header = "Movingwyze"
admin.site.site_title = "Movingwyze Admin Portal"
admin.site.index_title = "Welcome to Movingwyze Admin Portal"


class WarehouseInline(admin.TabularInline):
    """Inline admin for warehouses"""
    model = Warehouse
    extra = 1


class CompanyAdmin(admin.ModelAdmin):
    """Admin interface for Company model"""
    list_display = ('company_name', 'phone_number', 'company_email')
    search_fields = ('company_name', 'company_email')
    inlines = [WarehouseInline]


class WarehouseAdmin(admin.ModelAdmin):
    """Admin interface for Warehouse model"""
    list_display = ('warehouse_name', 'company', 'warehouse_phone')
    list_filter = ('company',)
    search_fields = ('warehouse_name', 'company__company_name')

admin.site.register(Company, CompanyAdmin)
admin.site.register(Warehouse, WarehouseAdmin)