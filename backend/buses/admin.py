from django.contrib import admin
from .models import Bus, Route, Schedule, Seat, Booking, Payment


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = (
        'bus_number', 'operator_name', 'total_seats', 'status',
        'available_seats', 'current_latitude', 'current_longitude', 'location_updated_at'
    )
    list_filter = ('status', 'created_at')
    search_fields = ('bus_number', 'operator_name')
    readonly_fields = ('created_at', 'updated_at', 'location_updated_at')


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('source', 'destination', 'distance_km', 'estimated_duration_hours', 'base_fare')
    list_filter = ('created_at',)
    search_fields = ('source', 'destination')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ('bus', 'route', 'departure_time', 'status', 'remaining_seats')
    list_filter = ('status', 'departure_time')
    search_fields = ('bus__bus_number', 'route__source', 'route__destination')
    readonly_fields = ('created_at', 'updated_at', 'remaining_seats')


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ('schedule', 'seat_number', 'status')
    list_filter = ('status', 'schedule')
    search_fields = ('schedule__bus__bus_number', 'seat_number')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_id', 'passenger_name', 'schedule', 'number_of_seats', 'total_fare', 'status', 'payment_status')
    list_filter = ('status', 'payment_status', 'booking_date')
    search_fields = ('booking_id', 'passenger_name', 'passenger_email')
    readonly_fields = ('booking_id', 'booking_date', 'updated_at')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'booking', 'amount', 'payment_method', 'status')
    list_filter = ('status', 'payment_method', 'created_at')
    search_fields = ('transaction_id', 'booking__booking_id')
    readonly_fields = ('created_at', 'updated_at', 'paid_at')
