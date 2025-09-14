from rest_framework import serializers
from .models import Company, Warehouse

class CompanySerializer(serializers.ModelSerializer):
    """Serializer for Company model"""
    class Meta:
        model = Company
        fields = '__all__'


class WarehouseSerializer(serializers.ModelSerializer):
    """Serializer for Warehouse model"""
    company_name = serializers.CharField(source='company.company_name', read_only=True)
    
    class Meta:
        model = Warehouse
        fields = '__all__'
        read_only_fields = ['id']


class WarehouseDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Warehouse with company info"""
    company = CompanySerializer(read_only=True)
    
    class Meta:
        model = Warehouse
        fields = '__all__'