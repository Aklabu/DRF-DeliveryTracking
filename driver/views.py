from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from loadsheet.models import LoadSheetHeader, LoadSheetTask
from loadsheet.serializers import LoadSheetDetailSerializer, LoadSheetTaskSerializer, DriverLoadSheetUpdateSerializer
from accounts.views import APIResponse


class StandardPagination(PageNumberPagination):
    """Standard pagination class"""
    page_size = 15
    page_size_query_param = 'page_size'
    max_page_size = 100


class CurrentOrdersView(APIView):
    """View for fetching current (incomplete) orders for the logged-in driver"""
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    
    def get(self, request):
        """Get current orders for the driver"""
        if not request.user.is_driver:
            return APIResponse.error("Access denied. Drivers only.", status=status.HTTP_403_FORBIDDEN)
            
        orders = LoadSheetHeader.objects.filter(
            driver=request.user,
            loadsheet_status=False
        ).select_related('company', 'warehouse').order_by('-date')
        
        # Paginate results
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(orders, request)
        
        # Simplified serializer for list view
        data = [
            {
                'loadsheet_id': order.loadsheet_id,
                'company': order.company_name,
                'date': order.date,
                'status': 'Complete' if order.loadsheet_status else 'Incomplete'
            }
            for order in page
        ]
        
        return paginator.get_paginated_response(data)


class CurrentOrderDetailView(APIView):
    """View for fetching details of a specific current order"""
    permission_classes = [IsAuthenticated]
    
    def get_object(self, loadsheet_id):
        """Get load sheet object or return 404"""
        try:
            return LoadSheetHeader.objects.select_related(
                'company', 'warehouse', 'driver', 'footer'
            ).prefetch_related('tasks').get(loadsheet_id=loadsheet_id)
        except LoadSheetHeader.DoesNotExist:
            return None
    
    def get(self, request, loadsheet_id):
        """Get order details"""
        if not request.user.is_driver:
            return APIResponse.error("Access denied. Drivers only.", status=status.HTTP_403_FORBIDDEN)
            
        order = self.get_object(loadsheet_id)
        if not order:
            return APIResponse.error("Order not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check if the order belongs to the current driver
        if order.driver != request.user:
            return APIResponse.error("Access denied. This order doesn't belong to you.", 
                                   status=status.HTTP_403_FORBIDDEN)
            
        serializer = LoadSheetDetailSerializer(order)
        return APIResponse.success("Order details retrieved successfully", serializer.data)


class UpdateCurrentOrderView(APIView):
    """View for updating current order details"""
    permission_classes = [IsAuthenticated]
    
    def get_object(self, loadsheet_id):
        """Get load sheet object or return 404"""
        try:
            return LoadSheetHeader.objects.get(loadsheet_id=loadsheet_id)
        except LoadSheetHeader.DoesNotExist:
            return None
    
    def patch(self, request, loadsheet_id):
    	"""Update order details"""
    	if not request.user.is_driver:
            return APIResponse.error("Access denied. Drivers only.", status=status.HTTP_403_FORBIDDEN)
        
<<<<<<< HEAD
    	order = self.get_object(loadsheet_id)
    	if not order:
            return APIResponse.error("Order not found", status=status.HTTP_404_NOT_FOUND)
        
    	# Check if the order belongs to the current driver
    	if order.driver != request.user:
            return APIResponse.error("Access denied. This order doesn't belong to you.", 
                               status=status.HTTP_403_FORBIDDEN)
        
    	serializer = DriverLoadSheetUpdateSerializer(order, data=request.data, partial=True)
    	if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Order updated successfully", LoadSheetDetailSerializer(order).data)
    	return APIResponse.error("Order update failed", serializer.errors)
=======
        order = self.get_object(loadsheet_id)
        if not order:
            return APIResponse.error("Order not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check if the order belongs to the current driver
        if order.driver != request.user:
            return APIResponse.error("Access denied. This order doesn't belong to you.", 
                                status=status.HTTP_403_FORBIDDEN)
            
        serializer = DriverLoadSheetUpdateSerializer(order, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Order updated successfully", LoadSheetDetailSerializer(order).data)
        return APIResponse.error("Order update failed", serializer.errors)
>>>>>>> 442a021afc08b3a9afac26bb55d14807aa9c84ed

class AddTaskView(APIView):
    """View for adding a new task to a load sheet"""
    permission_classes = [IsAuthenticated]
    
    def get_loadsheet(self, loadsheet_id):
        """Get load sheet object or return 404"""
        try:
            return LoadSheetHeader.objects.get(loadsheet_id=loadsheet_id)
        except LoadSheetHeader.DoesNotExist:
            return None
    
    def post(self, request, loadsheet_id):
        """Add a new task"""
        if not request.user.is_driver:
            return APIResponse.error("Access denied. Drivers only.", status=status.HTTP_403_FORBIDDEN)
            
        loadsheet = self.get_loadsheet(loadsheet_id)
        if not loadsheet:
            return APIResponse.error("Load sheet not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check if the load sheet belongs to the current driver
        if loadsheet.driver != request.user:
            return APIResponse.error("Access denied. This load sheet doesn't belong to you.", 
                                   status=status.HTTP_403_FORBIDDEN)
        
        # Check if load sheet is completed
        if loadsheet.loadsheet_status:
            return APIResponse.error("Cannot add tasks to a completed load sheet", 
                                   status=status.HTTP_400_BAD_REQUEST)
            
        serializer = LoadSheetTaskSerializer(data=request.data, context={'loadsheet': loadsheet})
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success(
                "Task added successfully",
                serializer.data,
                status.HTTP_201_CREATED
            )
        return APIResponse.error("Task creation failed", serializer.errors)
    

class UpdateTaskView(APIView):
    """View for updating a task"""
    permission_classes = [IsAuthenticated]
    
    def get_task(self, task_id):
        """Get task object or return 404"""
        try:
            return LoadSheetTask.objects.select_related('loadsheet').get(pk=task_id)
        except LoadSheetTask.DoesNotExist:
            return None
    
    def patch(self, request, task_id):
        """Update task details"""
        if not request.user.is_driver:
            return APIResponse.error("Access denied. Drivers only.", status=status.HTTP_403_FORBIDDEN)
            
        task = self.get_task(task_id)
        if not task:
            return APIResponse.error("Task not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check if the task belongs to the current driver
        if task.loadsheet.driver != request.user:
            return APIResponse.error("Access denied. This task doesn't belong to you.", 
                                   status=status.HTTP_403_FORBIDDEN)
            
        serializer = LoadSheetTaskSerializer(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return APIResponse.success("Task updated successfully", serializer.data)
        return APIResponse.error("Task update failed", serializer.errors)


class UpdateTaskStatusView(APIView):
    """View for updating task status"""
    permission_classes = [IsAuthenticated]
    
    def get_task(self, task_id):
        """Get task object or return 404"""
        try:
            return LoadSheetTask.objects.select_related('loadsheet').get(pk=task_id)
        except LoadSheetTask.DoesNotExist:
            return None
    
    def patch(self, request, task_id):
        """Update task status"""
        if not request.user.is_driver:
            return APIResponse.error("Access denied. Drivers only.", status=status.HTTP_403_FORBIDDEN)
            
        task = self.get_task(task_id)
        if not task:
            return APIResponse.error("Task not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check if the task belongs to the current driver
        if task.loadsheet.driver != request.user:
            return APIResponse.error("Access denied. This task doesn't belong to you.", 
                                   status=status.HTTP_403_FORBIDDEN)
            
        # Only allow updating the status field
        new_status = request.data.get('status')
        if not new_status or new_status not in dict(LoadSheetTask.STATUS_CHOICES).keys():
            return APIResponse.error("Invalid status value", status=status.HTTP_400_BAD_REQUEST)
            
        task.status = new_status
        task.save()
        
        return APIResponse.success("Task status updated successfully", LoadSheetTaskSerializer(task).data)


class OrderHistoryView(APIView):
    """View for fetching order history for the logged-in driver"""
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    
    def get(self, request):
        """Get order history for the driver"""
        if not request.user.is_driver:
            return APIResponse.error("Access denied. Drivers only.", status=status.HTTP_403_FORBIDDEN)
            
        orders = LoadSheetHeader.objects.filter(
            driver=request.user,
            loadsheet_status=True
        ).select_related('company', 'warehouse').order_by('-date')
        
        # Paginate results
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(orders, request)
        
        # Simplified serializer for list view
        data = [
            {
                'loadsheet_id': order.loadsheet_id,
                'company': order.company_name,
                'date': order.date,
                'status': 'Complete'
            }
            for order in page
        ]
        
        return paginator.get_paginated_response(data)


class OrderHistoryDetailView(APIView):
    """View for fetching details of a specific historical order"""
    permission_classes = [IsAuthenticated]
    
    def get_object(self, loadsheet_id):
        """Get load sheet object or return 404"""
        try:
            return LoadSheetHeader.objects.select_related(
                'company', 'warehouse', 'driver', 'footer'
            ).prefetch_related('tasks').get(loadsheet_id=loadsheet_id)
        except LoadSheetHeader.DoesNotExist:
            return None
    
    def get(self, request, loadsheet_id):
        """Get order history details"""
        if not request.user.is_driver:
            return APIResponse.error("Access denied. Drivers only.", status=status.HTTP_403_FORBIDDEN)
            
        order = self.get_object(loadsheet_id)
        if not order:
            return APIResponse.error("Order not found", status=status.HTTP_404_NOT_FOUND)
            
        # Check if the order belongs to the current driver
        if order.driver != request.user:
            return APIResponse.error("Access denied. This order doesn't belong to you.", 
                                   status=status.HTTP_403_FORBIDDEN)
            
        # Only allow viewing completed orders
        if not order.loadsheet_status:
            return APIResponse.error("This order is not yet completed", 
                                   status=status.HTTP_400_BAD_REQUEST)
            
        serializer = LoadSheetDetailSerializer(order)
        return APIResponse.success("Order history details retrieved successfully", serializer.data)
