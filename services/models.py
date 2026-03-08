from django.db import models
from django.contrib.auth.models import User
from login.models import Profile

class ServiceType(models.Model):
    name = models.CharField(max_length=100, unique=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=1000, blank=True, null=True)
    photo=models.ImageField(upload_to='services_type/', blank=True, null=True)
    def __str__(self):
        return self.name


class Machine(models.Model):
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    name = models.CharField(max_length=50)
    type = models.CharField(max_length=50)
    status = models.CharField(max_length=20, default="Active")
    location = models.CharField(max_length=100)
    assigned_to = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    profile_image = models.ImageField(upload_to='machines/', blank=True, null=True)

    def __str__(self):
        return self.name


class Service(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    service_type = models.ForeignKey(ServiceType, on_delete=models.CASCADE)
    vehicle_number = models.CharField(max_length=50)
    date = models.DateTimeField()
    is_paid = models.BooleanField(default=False)
    assigned_machine = models.ForeignKey(
        Machine,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="services_assigned"
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    mechanic_notes = models.TextField(blank=True)
    is_new_for_mechanic = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.service_type.name} - {self.vehicle_number}"


class Job(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Ongoing', 'Ongoing'),
        ('Completed', 'Completed'),
    ]

    service = models.OneToOneField(Service, on_delete=models.CASCADE, null=True, blank=True)
    machine = models.ForeignKey(
        Machine,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    job_name = models.CharField(max_length=100)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(blank=True, null=True)

    assigned_mechanic = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.job_name


class History(models.Model):
    machine = models.ForeignKey(Machine,on_delete=models.SET_NULL,null=True,blank=True)
    event = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.machine.name} - {self.event[:30]}"


class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    service = models.ForeignKey(ServiceType, on_delete=models.CASCADE)   # FIXED
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=50, default="Online")
    transaction_id = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - ₹{self.amount} for {self.service}"

class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=20)
    contact = models.CharField(max_length=12)
    email = models.EmailField(unique=True)
    vehicle_no = models.CharField(max_length=10, blank=True, null=True)
    model = models.CharField(max_length=12, blank=True, null=True)

    def __str__(self):
        return self.name



class Mechanic(models.Model):
    mechanic_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=20)
    skill = models.CharField(max_length=200, blank=True, null=True)
    contact = models.CharField(max_length=20, blank=True, null=True)


    def __str__(self):
        return self.name

    
class Appointment(models.Model):
    STATUS_OPTIONS = (
        ('Scheduled', 'Scheduled'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    )

    app_id = models.AutoField(primary_key=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    mechanic = models.ForeignKey(Mechanic, on_delete=models.SET_NULL, null=True, blank=True)
    service = models.ForeignKey(ServiceType, on_delete=models.CASCADE)
    date = models.DateTimeField()
    vehicle_number = models.CharField(max_length=20)
    vehicle_model = models.CharField(max_length=10, blank=True, null=True)
    status = models.CharField(max_length=50, default='Scheduled')
    vehicle_number = models.CharField(max_length=50, blank=True, null=True)
    vehicle_model = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"Appointment {self.app_id}"


class Invoice(models.Model):
    PAYMENT_STATUS = (
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Cancelled', 'Cancelled'),
    )

    invoice_id = models.AutoField(primary_key=True)
    app = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateField()
    payment_status = models.CharField(max_length=10, default='Pending')

    def __str__(self):
        return f"Invoice {self.invoice_id}"

class Vehicle(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    vehicle_no = models.CharField(max_length=20)
    model = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.vehicle_no}"
