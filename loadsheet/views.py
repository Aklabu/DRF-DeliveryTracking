from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.pagination import PageNumberPagination
from .models import LoadSheetHeader, LoadSheetTask, LoadSheetFooter
from .serializers import (
    LoadSheetHeaderSerializer, LoadSheetDetailSerializer,
    LoadSheetTaskSerializer, LoadSheetFooterSerializer
)
from accounts.views import APIResponse
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import LoadSheetHeader


def load_sheet_detail_view(request, loadsheet_id):
    loadsheet = get_object_or_404(LoadSheetHeader, loadsheet_id=loadsheet_id)
    tasks = loadsheet.tasks.all()
    
    # Get or create footer
    footer, created = LoadSheetFooter.objects.get_or_create(loadsheet=loadsheet)
    
    context = {
        'loadsheet': loadsheet,
        'tasks': tasks,
        'footer': footer,
    }
    return render(request, 'loadsheet/loadsheet_detail.html', context)


class StandardPagination(PageNumberPagination):
    """Standard pagination class"""
    page_size = 15
    page_size_query_param = 'page_size'
    max_page_size = 100


class LoadSheetListView(APIView):
    """View for listing and creating load sheets"""
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    
    def get(self, request):
        """Get list of load sheets based on status filter"""
        status_filter = request.GET.get('status', 'incomplete')
        
        if status_filter == 'complete':
            loadsheets = LoadSheetHeader.objects.filter(loadsheet_status=True)
        else:
            loadsheets = LoadSheetHeader.objects.filter(loadsheet_status=False)
        
        loadsheets = loadsheets.select_related('company', 'warehouse', 'driver').order_by('-date')
        
        # Paginate results
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(loadsheets, request)
        
        serializer = LoadSheetHeaderSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
    
    def post(self, request):
        """Create a new load sheet"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        serializer = LoadSheetHeaderSerializer(data=request.data)
        if serializer.is_valid():
            loadsheet = serializer.save()
            
            # Create footer automatically
            LoadSheetFooter.objects.create(loadsheet=loadsheet)
            
            return APIResponse.success(
                "Load sheet created successfully",
                LoadSheetDetailSerializer(loadsheet).data,
                status.HTTP_201_CREATED
            )
        return APIResponse.error("Load sheet creation failed", serializer.errors)


class LoadSheetDetailView(APIView):
    """View for retrieving, updating, and deleting a load sheet"""
    permission_classes = [IsAuthenticated]
    
    def get_object(self, pk):
        """Get load sheet object or return 404"""
        try:
            return LoadSheetHeader.objects.select_related(
                'company', 'warehouse', 'driver', 'footer'
            ).prefetch_related('tasks').get(pk=pk)
        except LoadSheetHeader.DoesNotExist:
            return None
    
    def get(self, request, pk):
        """Get load sheet details"""
        loadsheet = self.get_object(pk)
        if not loadsheet:
            return APIResponse.error("Load sheet not found", status=status.HTTP_404_NOT_FOUND)
            
        serializer = LoadSheetDetailSerializer(loadsheet)
        return APIResponse.success("Load sheet retrieved successfully", serializer.data)
    
    def put(self, request, pk):
        """Update load sheet details"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        loadsheet = self.get_object(pk)
        if not loadsheet:
            return APIResponse.error("Load sheet not found", status=status.HTTP_404_NOT_FOUND)
            
        serializer = LoadSheetHeaderSerializer(loadsheet, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Load sheet updated successfully", serializer.data)
        return APIResponse.error("Load sheet update failed", serializer.errors)
    
    def delete(self, request, pk):
        """Delete a load sheet"""
        if not request.user.is_admin:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        loadsheet = self.get_object(pk)
        if not loadsheet:
            return APIResponse.error("Load sheet not found", status=status.HTTP_404_NOT_FOUND)
            
        loadsheet.delete()
        return APIResponse.success("Load sheet deleted successfully")


class LoadSheetTaskView(APIView):
    """View for managing load sheet tasks"""
    permission_classes = [IsAuthenticated]
    
    def get_loadsheet(self, pk):
        """Get load sheet object or return 404"""
        try:
            return LoadSheetHeader.objects.get(pk=pk)
        except LoadSheetHeader.DoesNotExist:
            return None
    
    def post(self, request, loadsheet_id):
        """Add a new task to a load sheet"""
        loadsheet = self.get_loadsheet(loadsheet_id)
        if not loadsheet:
            return APIResponse.error("Load sheet not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check permissions
        if not request.user.is_admin and request.user != loadsheet.driver:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        serializer = LoadSheetTaskSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(loadsheet=loadsheet)
            return APIResponse.success(
                "Task added successfully",
                serializer.data,
                status.HTTP_201_CREATED
            )
        return APIResponse.error("Task creation failed", serializer.errors)


class LoadSheetTaskDetailView(APIView):
    """View for managing specific load sheet tasks"""
    permission_classes = [IsAuthenticated]
    
    def get_task(self, task_id):
        """Get task object or return 404"""
        try:
            return LoadSheetTask.objects.select_related('loadsheet').get(pk=task_id)
        except LoadSheetTask.DoesNotExist:
            return None
    
    def patch(self, request, task_id):
        """Update a task"""
        task = self.get_task(task_id)
        if not task:
            return APIResponse.error("Task not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check permissions
        if not request.user.is_admin and request.user != task.loadsheet.driver:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        serializer = LoadSheetTaskSerializer(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Task updated successfully", serializer.data)
        return APIResponse.error("Task update failed", serializer.errors)


class LoadSheetFooterUpdateView(APIView):
    """View for updating load sheet footer"""
    permission_classes = [IsAuthenticated]
    
    def get_footer(self, loadsheet_id):
        """Get footer object or return 404"""
        try:
            return LoadSheetFooter.objects.select_related('loadsheet').get(loadsheet_id=loadsheet_id)
        except LoadSheetFooter.DoesNotExist:
            return None
    
    def patch(self, request, loadsheet_id):
        """Update footer"""
        footer = self.get_footer(loadsheet_id)
        if not footer:
            return APIResponse.error("Footer not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check permissions
        if not request.user.is_admin and request.user != footer.loadsheet.driver:
            return APIResponse.error("Permission denied", status=status.HTTP_403_FORBIDDEN)
            
        serializer = LoadSheetFooterSerializer(footer, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Footer updated successfully", serializer.data)
        return APIResponse.error("Footer update failed", serializer.errors)