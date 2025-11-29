from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from loadsheet.models import LoadSheetTask
from loadsheet.serializers import LoadSheetTaskSerializer
from accounts.views import APIResponse


class TrackingSearchView(APIView):
    """View for searching load sheet tasks by job ID"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        """Search for a task by job ID"""
        job_id = request.GET.get('job_id')
        
        if not job_id:
            return APIResponse.error("job_id parameter is required")
        
        try:
            task = LoadSheetTask.objects.select_related(
                'loadsheet', 'loadsheet__driver'
            ).get(job_id=job_id)
        except LoadSheetTask.DoesNotExist:
            return APIResponse.error("No task found for the given job ID")
        
        # Prepare response data
        task_data = LoadSheetTaskSerializer(task).data
        loadsheet = task.loadsheet
        
        response_data = {
            'task': task_data,
            'loadsheet': {
                'driver_name': loadsheet.driver_name,
                'driver_phone': loadsheet.driver_phone,
                'date': loadsheet.date
            }
        }
        
        return APIResponse.success("Task found successfully", response_data)