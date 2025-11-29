from django.contrib import admin
from django.urls import reverse
from .models import LoadSheetHeader, LoadSheetTask, LoadSheetFooter
from django.utils.html import format_html


class LoadSheetTaskInline(admin.StackedInline):
    """Inline admin for load sheet tasks (vertical mode)"""
    model = LoadSheetTask
    extra = 1
    readonly_fields = ('total', 'task_id')
    verbose_name = "Job ID"
    verbose_name_plural = "Job ID"


class LoadSheetFooterInline(admin.StackedInline):
    """Inline admin for load sheet footer"""
    model = LoadSheetFooter
    can_delete = False
    verbose_name_plural = 'Footer'
    readonly_fields = ('transportation_cost', 'total_to_collect', 'due_to_carrier', 'total_blankets')
    fields = ('additional_cost', 'transportation_cost', 'total_to_collect', 'due_to_carrier', 'total_blankets', 'remarks')


class LoadSheetHeaderAdmin(admin.ModelAdmin):
    """Admin interface for LoadSheetHeader model"""
    list_display = ('loadsheet_id', 'company_name', 'driver_name', 'date', 'loadsheet_status')
    list_filter = ('loadsheet_status', 'date', 'company')
    search_fields = ('loadsheet_id', 'company_name', 'driver_name')
    inlines = [LoadSheetTaskInline, LoadSheetFooterInline]
    readonly_fields = ('company_name', 'company_address', 
                       'warehouse_address', 'driver_name', 'driver_phone',)
    list_per_page = 20  # Show 20 load sheets per page
    
    def view_load_sheet(self, obj):
        # Only show the button if the object has been saved and has a loadsheet_id
        if obj and obj.loadsheet_id:
            url = reverse('loadsheet-detail', kwargs={'loadsheet_id': obj.loadsheet_id})
            return format_html('<a class="button" href="{}" target="_blank">View Load Sheet</a>', url)
        return "-"
    
    view_load_sheet.short_description = 'View Load Sheet'
    
    # custom button to change form
    change_form_template = 'admin/loadsheet/loadsheetheader/change_form.html'


class LoadSheetTaskAdmin(admin.ModelAdmin):
    """Admin interface for LoadSheetTask model"""
    list_display = ('job_id', 'customer_name', 'loadsheet', 'status', 'total')
    list_filter = ('status', 'loadsheet__company')
    search_fields = ('job_id', 'customer_name', 'customer_phone')
    readonly_fields = ('job_id',)
    list_per_page = 20  # Show 20 tasks per page


admin.site.register(LoadSheetHeader, LoadSheetHeaderAdmin)
admin.site.register(LoadSheetTask, LoadSheetTaskAdmin)
