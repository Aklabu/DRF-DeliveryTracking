from django.db import models
from django.core.validators import MinValueValidator
from accounts.models import CustomUser
from companies.models import Company, Warehouse


class LoadSheetHeader(models.Model):
    """Model for Load Sheet header information"""
    
    STATUS_CHOICES = (
        (False, 'Incomplete'),
        (True, 'Complete'),
    )
    
    # Auto-generated 4-digit ID (CHANGED from 6 to 4 digits)
    loadsheet_id = models.CharField(max_length=4, unique=True, editable=False)
    
    # Foreign keys
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    driver = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'is_driver': True})
    
    # Auto-filled fields (cached for performance)
    company_name = models.CharField(max_length=255, blank=True)
    company_address = models.TextField(blank=True)
    warehouse_address = models.TextField(blank=True)
    driver_name = models.CharField(max_length=100, blank=True)
    driver_phone = models.CharField(max_length=17, blank=True, null=True)
    
    # Required fields
    date = models.DateField()
    inventory_check = models.BooleanField(default=False)
    
    # Auto-updated status
    loadsheet_status = models.BooleanField(choices=STATUS_CHOICES, default=False)
    
    def save(self, *args, **kwargs):
        """Override save to auto-generate ID and populate cached fields"""
        if not self.loadsheet_id:
            # Get the last loadsheet ID and increment (CHANGED to 4-digit format)
            last_loadsheet = LoadSheetHeader.objects.order_by('loadsheet_id').last()
            if last_loadsheet:
                last_id = int(last_loadsheet.loadsheet_id)
                new_id = str(last_id + 1).zfill(4)  # Changed to zfill(4)
            else:
                new_id = '0001'  # Changed from '000001' to '0001'
            self.loadsheet_id = new_id
        
        # Populate cached fields
        if self.company:
            self.company_name = self.company.company_name
            self.company_address = self.company.company_address or ''
        
        if self.warehouse:
            self.warehouse_address = self.warehouse.warehouse_address or ''
        
        if self.driver:
            self.driver_name = self.driver.full_name
            self.driver_phone = self.driver.phone_number
        
        super().save(*args, **kwargs)
    
    def update_status(self):
        """Update loadsheet status based on tasks"""
        tasks = self.tasks.all()
        if tasks.exists() and all(task.status == 'complete' for task in tasks):
            self.loadsheet_status = True
        else:
            self.loadsheet_status = False
        self.save()
    
    def update_footer_calculations(self):
        """Update footer calculations automatically"""
        try:
            footer = self.footer
        except LoadSheetFooter.DoesNotExist:
            # Create footer if it doesn't exist
            footer = LoadSheetFooter.objects.create(loadsheet=self)
        
        # Calculate sum of all task totals
        tasks_total = self.tasks.aggregate(
            total_sum=models.Sum('total', default=0.0)
        )['total_sum'] or 0.0
        
        # Calculate sum of all customer balances
        total_to_collect = self.tasks.aggregate(
            balance_sum=models.Sum('customer_balance', default=0.0)
        )['balance_sum'] or 0.0
        
        # Update transportation_cost (sum of task totals + additional_cost)
        footer.transportation_cost = tasks_total + (footer.additional_cost or 0.0)
        
        # Update total_to_collect (sum of customer_balance)
        footer.total_to_collect = total_to_collect
        
        # Calculate due_to_carrier
        footer.due_to_carrier = footer.transportation_cost - footer.total_to_collect
        
        footer.save()
    
    class Meta:
        verbose_name = "Load Sheet"
        verbose_name_plural = "Load Sheet List"

    def __str__(self):
        return f"LoadSheet #{self.loadsheet_id} - {self.company_name}"


class LoadSheetTask(models.Model):
    """Model for Load Sheet tasks"""
    
    STATUS_CHOICES = (
        ('not_picked', 'Not Picked'),
        ('picked', 'Picked'),
        ('trip_start', 'Trip Start'),
        ('complete', 'Complete'),
    )
    
    # Auto-generated 6-digit sequential ID as primary key (CHANGED from 4 to 6 digits)
    task_id = models.CharField(max_length=6, primary_key=True, editable=False, default='000000')
    
    # Foreign key to header
    loadsheet = models.ForeignKey(LoadSheetHeader, on_delete=models.CASCADE, related_name='tasks')
    
    # Customer information
    customer_name = models.CharField(max_length=255)
    customer_phone = models.CharField(max_length=17)
    customer_email = models.EmailField(blank=True, null=True)
    customer_address = models.CharField(max_length=500, blank=True, null=True)
    
    # Job information
    job_id = models.CharField(max_length=100, unique=True)
    from_location = models.CharField(max_length=255)
    to_location = models.CharField(max_length=255)
    
    # Pricing information
    cubic_feet = models.FloatField(validators=[MinValueValidator(0.0)])
    price_per_cubic_feet = models.FloatField(validators=[MinValueValidator(0.0)])
    total = models.FloatField(validators=[MinValueValidator(0.0)], blank=True, null=True)
    
    # Additional information
    blanket = models.IntegerField(blank=True, null=True)
    customer_balance = models.FloatField(validators=[MinValueValidator(0.0)], blank=True, null=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_picked')
    
    def save(self, *args, **kwargs):
        """Override save to auto-generate task_id and calculate total"""
        # Calculate total before saving
        if self.cubic_feet is not None and self.price_per_cubic_feet is not None:
            self.total = self.cubic_feet * self.price_per_cubic_feet
        
        # Generate sequential task_id if it's the default value (CHANGED to 6-digit format)
        if self.task_id == '000000':
            # Get the last task ID and increment
            last_task = LoadSheetTask.objects.exclude(task_id='000000').order_by('task_id').last()
            if last_task:
                last_id = int(last_task.task_id)
                new_id = str(last_id + 1).zfill(6)  # Changed to zfill(6)
            else:
                new_id = '000001'  # Changed from '0001' to '000001'
            self.task_id = new_id
        
        super().save(*args, **kwargs)
        
        # Update parent loadsheet status and footer calculations
        self.loadsheet.update_status()
        self.loadsheet.update_footer_calculations()
    
    def __str__(self):
        return f"Task #{self.task_id} - {self.customer_name} - {self.job_id}"


class LoadSheetFooter(models.Model):
    """Model for Load Sheet footer information"""
    
    # One-to-one relationship with header
    loadsheet = models.OneToOneField(LoadSheetHeader, on_delete=models.CASCADE, related_name='footer')
    
    # Financial information
    additional_cost = models.FloatField(validators=[MinValueValidator(0.0)], default=0.0, blank=True, null=True)
    transportation_cost = models.FloatField(validators=[MinValueValidator(0.0)], blank=True, null=True)
    total_to_collect = models.FloatField(validators=[MinValueValidator(0.0)], blank=True, null=True)
    due_to_carrier = models.FloatField(validators=[MinValueValidator(0.0)], blank=True, null=True)
    remarks = models.CharField(blank=True, null=True)
    
    def __str__(self):
        return f"Footer for LoadSheet #{self.loadsheet.loadsheet_id}"