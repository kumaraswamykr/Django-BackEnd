from django.db import models


class Employee(models.Model):
    # Basic Details
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=15)
    department = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    site = models.CharField(max_length=100)
    employee_id = models.CharField(max_length=50, unique=True)
    start_date = models.DateField()
    date_of_resignation = models.CharField(max_length=100)
    status = models.CharField(max_length=100, blank=True, null=True)

    # General Details
    email = models.EmailField()
    aadhar_number = models.CharField(max_length=12, unique=True)
    pan_number = models.CharField(max_length=10)
    bank_account_number = models.CharField(max_length=50)
    ifsc_code = models.CharField(max_length=11)
    alternate_mobile_number = models.CharField(max_length=15, blank=True, null=True)

    # File Uploads (JPEG only, add Pillow library)
    aadhar_card_photo = models.ImageField(upload_to='employee_docs/aadhar/')
    pan_card_photo = models.ImageField(upload_to='employee_docs/pan/')
    bank_passbook_photo = models.ImageField(upload_to='employee_docs/passbook/')
    employee_photo = models.ImageField(upload_to='employee_docs/photo/')

    # Permanent Address
    permanent_address = models.TextField()
    village = models.CharField(max_length=100)
    permanent_district = models.CharField(max_length=100)
    permanent_state = models.CharField(max_length=100)
    postal_pin_code = models.CharField(max_length=6)

    # Present Address
    present_address = models.TextField()
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True, null=True)
    present_district = models.CharField(max_length=100)
    present_state = models.CharField(max_length=100)

    # Other Details
    distance_from_work_location = models.CharField(max_length=20, blank=True, null=True)
    referred_by = models.CharField(max_length=100, blank=True, null=True)
    need_accommodation = models.CharField(max_length=10, choices=[('yes','Yes'),('no','No')])
    source_by = models.CharField(max_length=100, blank=True, null=True)

    # Additional Notes
    notes = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    

    

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.employee_id})"
    

class TFSusers(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('manager', 'Manager'),
        ('supervisor', 'supervisor'),
        ('employee', 'Employee'),
    ]
    username = models.CharField(max_length=100)
    Password = models.CharField(max_length=100)
    Email = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    company = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    # username, password, email, first_name, last_name already come from AbstractUser
    class Meta:
        db_table = 'TFSusers'
        managed = True
    def __str__(self):
        return f"{self.username} ({self.role} @ {self.company})"
    


class Client(models.Model):
    client_name = models.CharField(max_length=200, unique=True)
    address = models.TextField(blank=True, null=True)
    contact_person = models.CharField(max_length=150, blank=True, null=True)
    contact_email = models.EmailField(blank=True, null=True)
    contact_phone = models.CharField(max_length=20, blank=True, null=True)
    company_belongs = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'client'
        verbose_name = 'Client'
        verbose_name_plural = 'Clients'
        ordering = ['client_name']

    def __str__(self):
        return self.client_name
    

class Department(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='departments')
    department_name = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'department'
        verbose_name = 'Department'
        verbose_name_plural = 'Departments'
        unique_together = ('client', 'department_name')
        ordering = ['department_name']

    def __str__(self):
        return f"{self.department_name} ({self.client.client_name})"
    

class Designation(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='designations')
    designation_name = models.CharField(max_length=150)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'designation'
        verbose_name = 'Designation'
        verbose_name_plural = 'Designations'
        unique_together = ('department', 'designation_name')
        ordering = ['designation_name']

    def __str__(self):
        return f"{self.designation_name} ({self.department.department_name})"