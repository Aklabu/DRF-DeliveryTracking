from django.db import models
import uuid

class Company(models.Model):
    """Model for storing company information"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    company_email = models.EmailField(blank=True, null=True)
    company_address = models.TextField(blank=True, null=True)
    company_logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    
    def __str__(self):
        return self.company_name


class Warehouse(models.Model):
    """Model for storing warehouse information"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='warehouses')
    warehouse_name = models.CharField(max_length=255)
    warehouse_address = models.CharField(blank=True, null=True)
    warehouse_phone = models.CharField(max_length=20, blank=True, null=True)
    
    def __str__(self):
        return f"{self.warehouse_name} - {self.company.company_name}"