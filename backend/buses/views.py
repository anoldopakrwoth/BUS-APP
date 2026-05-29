from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from decimal import Decimal, InvalidOperation

from .models import Bus, Route, Schedule, Seat, Booking, Payment
from .serializers import (
    BusSerializer, RouteSerializer, ScheduleSerializer, 
    SeatSerializer, BookingSerializer, PaymentSerializer, 
    BookingDetailSerializer
)


class BusViewSet(viewsets.ModelViewSet):
    """ViewSet for Bus management"""
    queryset = Bus.objects.all()
    serializer_class = BusSerializer
    permission_classes = [AllowAny]
    
    @action(detail=True, methods=['get'])
    def available_seats(self, request, pk=None):
        """Get available seats for a bus"""
        bus = self.get_object()
        return Response({'available_seats': bus.available_seats})

    @action(detail=True, methods=['get'])
    def current_location(self, request, pk=None):
        """Return the current GPS location for a bus"""
        bus = self.get_object()
        return Response({
            'latitude': bus.current_latitude,
            'longitude': bus.current_longitude,
            'updated_at': bus.location_updated_at,
        })

    @action(detail=True, methods=['post', 'patch'])
    def update_location(self, request, pk=None):
        """Update the current GPS location for a bus."""
        bus = self.get_object()
        latitude = request.data.get('latitude')
        longitude = request.data.get('longitude')

        if latitude is None or longitude is None:
            return Response(
                {'error': 'Latitude and longitude are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            latitude = Decimal(str(latitude))
            longitude = Decimal(str(longitude))
        except (InvalidOperation, TypeError):
            return Response(
                {'error': 'Latitude and longitude must be numeric.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        bus.current_latitude = latitude
        bus.current_longitude = longitude
        bus.location_updated_at = timezone.now()
        bus.save(update_fields=['current_latitude', 'current_longitude', 'location_updated_at'])

        return Response(self.get_serializer(bus).data, status=status.HTTP_200_OK)


class RouteViewSet(viewsets.ModelViewSet):
    """ViewSet for Route management"""
    queryset = Route.objects.all()
    serializer_class = RouteSerializer
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search routes by source and destination"""
        source = request.query_params.get('source')
        destination = request.query_params.get('destination')
        
        routes = Route.objects.all()
        
        if source:
            routes = routes.filter(source__icontains=source)
        if destination:
            routes = routes.filter(destination__icontains=destination)
        
        serializer = self.get_serializer(routes, many=True)
        return Response(serializer.data)


class ScheduleViewSet(viewsets.ModelViewSet):
    """ViewSet for Schedule management"""
    queryset = Schedule.objects.all()
    serializer_class = ScheduleSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        """Filter schedules based on query parameters"""
        queryset = Schedule.objects.all()
        
        source = self.request.query_params.get('source')
        destination = self.request.query_params.get('destination')
        departure_date = self.request.query_params.get('departure_date')
        
        if source:
            queryset = queryset.filter(route__source__icontains=source)
        if destination:
            queryset = queryset.filter(route__destination__icontains=destination)
        if departure_date:
            queryset = queryset.filter(departure_time__date=departure_date)
        
        return queryset.order_by('departure_time')
    
    @action(detail=False, methods=['get'])
    def available_schedules(self, request):
        """Get available schedules with remaining seats"""
        schedules = self.get_queryset().filter(status='scheduled')
        
        data = []
        for schedule in schedules:
            if schedule.remaining_seats > 0:
                serializer = self.get_serializer(schedule)
                data.append(serializer.data)
        
        return Response(data)
    
    @action(detail=True, methods=['get'])
    def seats(self, request, pk=None):
        """Get seat information for a schedule"""
        schedule = self.get_object()
        seats = Seat.objects.filter(schedule=schedule)
        serializer = SeatSerializer(seats, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def initialize_seats(self, request, pk=None):
        """Initialize seats for a schedule"""
        schedule = self.get_object()
        bus = schedule.bus
        
        # Delete existing seats
        Seat.objects.filter(schedule=schedule).delete()
        
        # Create new seats
        seats = []
        for seat_num in range(1, bus.total_seats + 1):
            seats.append(Seat(schedule=schedule, seat_number=seat_num, status='available'))
        
        Seat.objects.bulk_create(seats)
        return Response({'status': 'Seats initialized', 'total_seats': bus.total_seats})


class SeatViewSet(viewsets.ModelViewSet):
    """ViewSet for Seat management"""
    queryset = Seat.objects.all()
    serializer_class = SeatSerializer
    permission_classes = [AllowAny]


class BookingViewSet(viewsets.ModelViewSet):
    """ViewSet for Booking management"""
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [AllowAny]
    
    def get_serializer_class(self):
        """Use different serializer for detail view"""
        if self.action == 'retrieve':
            return BookingDetailSerializer
        return BookingSerializer
    
    def create(self, request, *args, **kwargs):
        """Create a new booking"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        schedule = serializer.validated_data['schedule']
        seat_numbers = serializer.validated_data.get('seat_numbers', [])
        passenger_name = serializer.validated_data['passenger_name']
        total_fare = serializer.validated_data['total_fare']
        
        # Validate seat availability
        booked_seats = Seat.objects.filter(
            schedule=schedule,
            status='booked'
        ).values_list('seat_number', flat=True)
        
        for seat_num in seat_numbers:
            if seat_num in booked_seats:
                return Response(
                    {'error': f'Seat {seat_num} is already booked.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            if seat_num < 1 or seat_num > schedule.bus.total_seats:
                return Response(
                    {'error': f'Invalid seat number {seat_num}.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Create booking
        booking = Booking.objects.create(
            schedule=schedule,
            bus=schedule.bus,
            passenger_name=passenger_name,
            passenger_email=serializer.validated_data['passenger_email'],
            passenger_phone=serializer.validated_data['passenger_phone'],
            seat_numbers=seat_numbers,
            number_of_seats=len(seat_numbers),
            total_fare=total_fare,
            status='pending'
        )
        
        # Update seat status
        for seat_num in seat_numbers:
            Seat.objects.update_or_create(
                schedule=schedule,
                seat_number=seat_num,
                defaults={'status': 'booked'}
            )
        
        return Response(
            BookingDetailSerializer(booking).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=True, methods=['post'])
    def confirm(self, request, pk=None):
        """Confirm a booking"""
        booking = self.get_object()
        
        if booking.status == 'confirmed':
            return Response(
                {'error': 'Booking is already confirmed.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.status = 'confirmed'
        booking.save()
        
        return Response(
            BookingDetailSerializer(booking).data,
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a booking"""
        booking = self.get_object()
        
        if booking.status == 'cancelled':
            return Response(
                {'error': 'Booking is already cancelled.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        booking.cancel()
        
        return Response(
            {'status': 'Booking cancelled successfully'},
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search bookings by booking ID or passenger email"""
        booking_id = request.query_params.get('booking_id')
        email = request.query_params.get('email')
        
        bookings = Booking.objects.all()
        
        if booking_id:
            bookings = bookings.filter(booking_id__icontains=booking_id)
        if email:
            bookings = bookings.filter(passenger_email__icontains=email)
        
        serializer = BookingDetailSerializer(bookings, many=True)
        return Response(serializer.data)


class PaymentViewSet(viewsets.ModelViewSet):
    """ViewSet for Payment management"""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        """Create a payment for a booking"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        booking = serializer.validated_data['booking']
        
        if Payment.objects.filter(booking=booking).exists():
            return Response(
                {'error': 'Payment already exists for this booking.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        payment = Payment.objects.create(
            booking=booking,
            amount=booking.total_fare,
            payment_method=serializer.validated_data['payment_method'],
            transaction_id=serializer.validated_data['transaction_id'],
            status='completed',
            paid_at=timezone.now()
        )
        
        # Update booking payment status
        booking.payment_status = 'paid'
        booking.status = 'confirmed'
        booking.save()
        
        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['get'])
    def booking_payment(self, request):
        """Get payment for a booking"""
        booking_id = request.query_params.get('booking_id')
        
        try:
            payment = Payment.objects.get(booking__booking_id=booking_id)
            serializer = self.get_serializer(payment)
            return Response(serializer.data)
        except Payment.DoesNotExist:
            return Response(
                {'error': 'Payment not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
