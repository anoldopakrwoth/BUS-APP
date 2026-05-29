from rest_framework import serializers
from .models import Bus, Route, Schedule, Seat, Booking, Payment


class BusSerializer(serializers.ModelSerializer):
    available_seats = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Bus
        fields = [
            'id', 'bus_number', 'total_seats', 'operator_name', 'status',
            'current_latitude', 'current_longitude', 'location_updated_at',
            'available_seats', 'created_at'
        ]
        read_only_fields = ['created_at', 'available_seats', 'location_updated_at']


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = ['id', 'source', 'destination', 'distance_km', 'estimated_duration_hours', 'base_fare', 'created_at']
        read_only_fields = ['created_at']


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = ['id', 'seat_number', 'status', 'created_at']
        read_only_fields = ['created_at']


class ScheduleSerializer(serializers.ModelSerializer):
    bus_details = BusSerializer(source='bus', read_only=True)
    route_details = RouteSerializer(source='route', read_only=True)
    seats = SeatSerializer(many=True, read_only=True)
    remaining_seats = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Schedule
        fields = ['id', 'bus', 'bus_details', 'route', 'route_details', 'departure_time', 
                  'arrival_time', 'status', 'available_seats', 'remaining_seats', 'seats', 'created_at']
        read_only_fields = ['created_at', 'remaining_seats']


class BookingSerializer(serializers.ModelSerializer):
    schedule_details = ScheduleSerializer(source='schedule', read_only=True)
    
    class Meta:
        model = Booking
        fields = ['id', 'booking_id', 'schedule', 'schedule_details', 'passenger_name', 
                  'passenger_email', 'passenger_phone', 'seat_numbers', 'number_of_seats', 
                  'total_fare', 'status', 'payment_status', 'booking_date']
        read_only_fields = ['booking_id', 'booking_date']
    
    def validate(self, data):
        schedule = data.get('schedule')
        seat_numbers = data.get('seat_numbers', [])
        
        # Check seat availability
        booked_seats = Seat.objects.filter(
            schedule=schedule,
            status='booked'
        ).values_list('seat_number', flat=True)
        
        for seat_num in seat_numbers:
            if seat_num in booked_seats:
                raise serializers.ValidationError(f"Seat {seat_num} is already booked.")
        
        return data


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'booking', 'amount', 'payment_method', 'transaction_id', 'status', 'paid_at', 'created_at']
        read_only_fields = ['created_at', 'paid_at']


class BookingDetailSerializer(serializers.ModelSerializer):
    """Detailed booking view with payment info"""
    schedule_details = ScheduleSerializer(source='schedule', read_only=True)
    payment_details = PaymentSerializer(source='payment', read_only=True)
    
    class Meta:
        model = Booking
        fields = ['id', 'booking_id', 'schedule', 'schedule_details', 'passenger_name', 
                  'passenger_email', 'passenger_phone', 'seat_numbers', 'number_of_seats', 
                  'total_fare', 'status', 'payment_status', 'payment_details', 'booking_date']
        read_only_fields = ['booking_id', 'booking_date']
