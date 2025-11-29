from rest_framework import serializers
from accounts.models import CustomUser
from companies.models import Company, Warehouse
from .models import LoadSheetHeader, LoadSheetTask, LoadSheetFooter
from companies.serializers import CompanySerializer, WarehouseSerializer
from accounts.serializers import UserProfileSerializer


class LoadSheetTaskSerializer(serializers.ModelSerializer):
    """Serializer for LoadSheetTask model"""
    class Meta:
        model = LoadSheetTask
        fields = '__all__'
        read_only_fields = ['total', 'loadsheet', 'task_id']  # Make total and task_id read-only

    def create(self, validated_data):
        """Override create to handle the loadsheet relationship properly"""
        # loadsheet is passed in the context, not in validated_data
        loadsheet = self.context.get('loadsheet')
        if not loadsheet:
            raise serializers.ValidationError({"loadsheet": "Loadsheet is required"})
        
        validated_data['loadsheet'] = loadsheet
        return super().create(validated_data)


class LoadSheetFooterSerializer(serializers.ModelSerializer):
    """Serializer for LoadSheetFooter model"""
    class Meta:
        model = LoadSheetFooter
        fields = '__all__'
        read_only_fields = ['total_to_collect', 'total_blankets']  # Added total_blankets


class LoadSheetHeaderSerializer(serializers.ModelSerializer):
    """Serializer for LoadSheetHeader model"""
    company = CompanySerializer(read_only=True)
    warehouse = WarehouseSerializer(read_only=True)
    driver = UserProfileSerializer(read_only=True)
    company_id = serializers.PrimaryKeyRelatedField(
        queryset=Company.objects.all(), write_only=True, source='company'
    )
    warehouse_id = serializers.PrimaryKeyRelatedField(
        queryset=Warehouse.objects.all(), write_only=True, source='warehouse'
    )
    driver_id = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.filter(is_driver=True, is_approved=True),
        write_only=True,
        source='driver'
    )
    
    class Meta:
        model = LoadSheetHeader
        fields = '__all__'
        read_only_fields = ['company_name', 'company_address', 
                           'warehouse_address', 'driver_name', 'driver_phone', 
                           'loadsheet_status']


class LoadSheetDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for LoadSheet with tasks and footer"""
    company = CompanySerializer(read_only=True)
    warehouse = WarehouseSerializer(read_only=True)
    driver = UserProfileSerializer(read_only=True)
    tasks = LoadSheetTaskSerializer(many=True, read_only=True)
    footer = LoadSheetFooterSerializer(read_only=True)
    
    class Meta:
        model = LoadSheetHeader
        fields = '__all__'


class DriverLoadSheetUpdateSerializer(serializers.ModelSerializer):
    """Serializer for driver updates to load sheet"""
    additional_cost = serializers.FloatField(write_only=True, required=False)
    remarks = serializers.CharField(write_only=True, required=False, allow_blank=True, allow_null=True)
    
    class Meta:
        model = LoadSheetHeader
        fields = ['inventory_check', 'additional_cost', 'remarks']  # Include all declared fields
    
    def update(self, instance, validated_data):
        additional_cost = validated_data.pop('additional_cost', None)
        remarks = validated_data.pop('remarks', None)
        
        # Update header fields (only inventory_check exists on LoadSheetHeader)
        instance.inventory_check = validated_data.get('inventory_check', instance.inventory_check)
        instance.save()
        
        # Update or create footer
        try:
            footer = instance.footer
            if additional_cost is not None:
                footer.additional_cost = additional_cost
            if remarks is not None:
                footer.remarks = remarks
            footer.save()
            instance.update_footer_calculations()
        except LoadSheetFooter.DoesNotExist:
            # Create footer if it doesn't exist
            LoadSheetFooter.objects.create(
                loadsheet=instance,
                additional_cost=additional_cost or 0.0,
                remarks=remarks or ''
            )
        
<<<<<<< HEAD
        return instance
=======
        return instance
>>>>>>> 442a021afc08b3a9afac26bb55d14807aa9c84ed
