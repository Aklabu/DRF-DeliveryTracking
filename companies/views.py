from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.pagination import PageNumberPagination
from .models import Company, Warehouse
from .serializers import CompanySerializer, WarehouseSerializer, WarehouseDetailSerializer
from accounts.views import APIResponse


class StandardPagination(PageNumberPagination):
    """Standard pagination class"""
    page_size = 15
    page_size_query_param = 'page_size'
    max_page_size = 100


class CompanyListView(APIView):
    """View for listing and creating companies"""
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    
    def get(self, request):
        """Get list of companies"""
        companies = Company.objects.all().order_by('company_name')
        
        # Paginate results
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(companies, request)
        
        serializer = CompanySerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
    
    def post(self, request):
        """Create a new company"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        serializer = CompanySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success(
                "Company created successfully",
                serializer.data,
                status.HTTP_201_CREATED
            )
        return APIResponse.error("Company creation failed", serializer.errors)


class CompanyDetailView(APIView):
    """View for retrieving, updating, and deleting a company"""
    permission_classes = [IsAuthenticated]
    
    def get_object(self, pk):
        """Get company object or return 404"""
        try:
            return Company.objects.get(pk=pk)
        except Company.DoesNotExist:
            return None
    
    def get(self, request, pk):
        """Get company details"""
        company = self.get_object(pk)
        if not company:
            return APIResponse.error("Company not found", status=status.HTTP_404_NOT_FOUND)
            
        serializer = CompanySerializer(company)
        return APIResponse.success("Company retrieved successfully", serializer.data)
    
    def put(self, request, pk):
        """Update company details"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        company = self.get_object(pk)
        if not company:
            return APIResponse.error("Company not found", status=status.HTTP_404_NOT_FOUND)
            
        serializer = CompanySerializer(company, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Company updated successfully", serializer.data)
        return APIResponse.error("Company update failed", serializer.errors)
    
    def delete(self, request, pk):
        """Delete a company"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        company = self.get_object(pk)
        if not company:
            return APIResponse.error("Company not found", status=status.HTTP_404_NOT_FOUND)
            
        company.delete()
        return APIResponse.success("Company deleted successfully")


class WarehouseListView(APIView):
    """View for listing and creating warehouses"""
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    
    def get(self, request):
        """Get list of warehouses"""
        warehouses = Warehouse.objects.all().select_related('company').order_by('warehouse_name')
        
        # Paginate results
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(warehouses, request)
        
        serializer = WarehouseSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
    
    def post(self, request):
        """Create a new warehouse"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        serializer = WarehouseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success(
                "Warehouse created successfully",
                serializer.data,
                status.HTTP_201_CREATED
            )
        return APIResponse.error("Warehouse creation failed", serializer.errors)


class WarehouseDetailView(APIView):
    """View for retrieving, updating, and deleting a warehouse"""
    permission_classes = [IsAuthenticated]
    
    def get_object(self, pk):
        """Get warehouse object or return 404"""
        try:
            return Warehouse.objects.select_related('company').get(pk=pk)
        except Warehouse.DoesNotExist:
            return None
    
    def get(self, request, pk):
        """Get warehouse details"""
        warehouse = self.get_object(pk)
        if not warehouse:
            return APIResponse.error("Warehouse not found", status=status.HTTP_404_NOT_FOUND)
            
        serializer = WarehouseDetailSerializer(warehouse)
        return APIResponse.success("Warehouse retrieved successfully", serializer.data)
    
    def put(self, request, pk):
        """Update warehouse details"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        warehouse = self.get_object(pk)
        if not warehouse:
            return APIResponse.error("Warehouse not found", status=status.HTTP_404_NOT_FOUND)
            
        serializer = WarehouseSerializer(warehouse, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Warehouse updated successfully", serializer.data)
        return APIResponse.error("Warehouse update failed", serializer.errors)
    
    def delete(self, request, pk):
        """Delete a warehouse"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        warehouse = self.get_object(pk)
        if not warehouse:
            return APIResponse.error("Warehouse not found", status=status.HTTP_404_NOT_FOUND)
            
        warehouse.delete()
        return APIResponse.success("Warehouse deleted successfully")