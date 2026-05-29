from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class Bus(models.Model):
    """Model to represent a bus"""
    BUS_STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('maintenance', 'Maintenance'),
    ]
    
    bus_number = models.CharField(max_length=20, unique=True)
    total_seats = models.IntegerField()
    operator_name = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=BUS_STATUS_CHOICES, default='active')
    current_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_updated_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.bus_number} - {self.operator_name} ({self.total_seats} seats)"

    def update_location(self, latitude, longitude):
        self.current_latitude = latitude
        self.current_longitude = longitude
        self.location_updated_at = timezone.now()
        self.save(update_fields=['current_latitude', 'current_longitude', 'location_updated_at'])
    
    @property
    def available_seats(self):
        """Calculate available seats"""
        booked_count = Booking.objects.filter(
            bus=self,
            status__in=['confirmed', 'pending']
        ).aggregate(total=models.Count('id'))['total'] or 0
        return self.total_seats - booked_count


class Route(models.Model):
    """Model to represent a bus route"""
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    distance_km = models.FloatField()
    estimated_duration_hours = models.FloatField()
    base_fare = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['source', 'destination']
        unique_together = ['source', 'destination']
    
    def __str__(self):
        return f"{self.source} → {self.destination}"


class Schedule(models.Model):
    """Model to represent bus schedule"""
    SCHEDULE_STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='schedules')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='schedules')
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=SCHEDULE_STATUS_CHOICES, default='scheduled')
    available_seats = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['departure_time']
        unique_together = ['bus', 'route', 'departure_time']
    
    def __str__(self):
        return f"{self.bus.bus_number} - {self.route} - {self.departure_time}"
    
    def save(self, *args, **kwargs):
        if not self.available_seats:
            self.available_seats = self.bus.total_seats
        super().save(*args, **kwargs)
    
    @property
    def remaining_seats(self):
        """Get actual remaining seats"""
        booked_count = Booking.objects.filter(
            schedule=self,
            status__in=['confirmed', 'pending']
        ).count()
        return self.available_seats - booked_count


class Seat(models.Model):
    """Model to represent individual seats in a bus"""
    SEAT_STATUS_CHOICES = [
        ('available', 'Available'),
        ('booked', 'Booked'),
        ('blocked', 'Blocked'),
    ]
    
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='seats')
    seat_number = models.IntegerField()
    status = models.CharField(max_length=20, choices=SEAT_STATUS_CHOICES, default='available')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['schedule', 'seat_number']
        ordering = ['seat_number']
    
    def __str__(self):
        return f"Seat {self.seat_number} - {self.schedule}"


class Booking(models.Model):
    """Model to represent a booking"""
    BOOKING_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('unpaid', 'Unpaid'),
        ('paid', 'Paid'),
        ('refunded', 'Refunded'),
    ]
    
    booking_id = models.CharField(max_length=50, unique=True)
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='bookings')
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='bookings')
    passenger_name = models.CharField(max_length=100)
    passenger_email = models.EmailField()
    passenger_phone = models.CharField(max_length=15)
    seat_numbers = models.JSONField()  # Store list of seat numbers booked
    number_of_seats = models.IntegerField()
    total_fare = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=BOOKING_STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='unpaid')
    booking_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-booking_date']
    
    def __str__(self):
        return f"Booking {self.booking_id} - {self.passenger_name}"
    
    def clean(self):
        """Validate booking"""
        # Check if seats are available
        booked_seats = Seat.objects.filter(
            schedule=self.schedule,
            status='booked'
        ).values_list('seat_number', flat=True)
        
        for seat_num in self.seat_numbers:
            if seat_num in booked_seats:
                raise ValidationError(f"Seat {seat_num} is already booked.")
            if seat_num < 1 or seat_num > self.bus.total_seats:
                raise ValidationError(f"Invalid seat number {seat_num}.")
    
    def save(self, *args, **kwargs):
        if not self.booking_id:
            import uuid
            self.booking_id = f"BUS-{timezone.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        
        super().save(*args, **kwargs)
        
        # Update seat status
        if self.status == 'confirmed':
            for seat_num in self.seat_numbers:
                Seat.objects.update_or_create(
                    schedule=self.schedule,
                    seat_number=seat_num,
                    defaults={'status': 'booked'}
                )
    
    def cancel(self):
        """Cancel the booking and free up seats"""
        self.status = 'cancelled'
        self.save()
        
        # Free up seats
        for seat_num in self.seat_numbers:
            seat = Seat.objects.get(schedule=self.schedule, seat_number=seat_num)
            seat.status = 'available'
            seat.save()


class Payment(models.Model):
    """Model to represent payments"""
    PAYMENT_METHOD_CHOICES = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('upi', 'UPI'),
        ('net_banking', 'Net Banking'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    transaction_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Payment {self.transaction_id} - {self.amount}"
