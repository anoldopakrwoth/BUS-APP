from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from rest_framework.test import APIClient
from rest_framework import status
from .models import Bus, Route, Schedule, Seat, Booking, Payment


class BusModelTest(TestCase):
    """Test cases for Bus model"""
    
    def setUp(self):
        self.bus = Bus.objects.create(
            bus_number='BUS001',
            total_seats=50,
            operator_name='Travel Express',
            status='active'
        )
    
    def test_bus_creation(self):
        """Test bus creation"""
        self.assertEqual(self.bus.bus_number, 'BUS001')
        self.assertEqual(self.bus.total_seats, 50)
    
    def test_available_seats_property(self):
        """Test available seats calculation"""
        self.assertEqual(self.bus.available_seats, 50)


class RouteModelTest(TestCase):
    """Test cases for Route model"""
    
    def setUp(self):
        self.route = Route.objects.create(
            source='Mumbai',
            destination='Pune',
            distance_km=150,
            estimated_duration_hours=3.5,
            base_fare=Decimal('500.00')
        )
    
    def test_route_creation(self):
        """Test route creation"""
        self.assertEqual(self.route.source, 'Mumbai')
        self.assertEqual(self.route.destination, 'Pune')
        self.assertEqual(self.route.base_fare, Decimal('500.00'))


class BusAPITest(TestCase):
    """Test cases for Bus API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.bus = Bus.objects.create(
            bus_number='BUS001',
            total_seats=50,
            operator_name='Travel Express',
            status='active'
        )
    
    def test_list_buses(self):
        """Test listing all buses"""
        response = self.client.get('/api/v1/buses/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_create_bus(self):
        """Test creating a bus"""
        data = {
            'bus_number': 'BUS002',
            'total_seats': 45,
            'operator_name': 'Journey Comfort',
            'status': 'active'
        }
        response = self.client.post('/api/v1/buses/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Bus.objects.count(), 2)
    
    def test_get_bus_detail(self):
        """Test getting bus details"""
        response = self.client.get(f'/api/v1/buses/{self.bus.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['bus_number'], 'BUS001')


class RouteAPITest(TestCase):
    """Test cases for Route API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.route = Route.objects.create(
            source='Mumbai',
            destination='Pune',
            distance_km=150,
            estimated_duration_hours=3.5,
            base_fare=Decimal('500.00')
        )
    
    def test_list_routes(self):
        """Test listing all routes"""
        response = self.client.get('/api/v1/routes/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_create_route(self):
        """Test creating a route"""
        data = {
            'source': 'Delhi',
            'destination': 'Agra',
            'distance_km': 240,
            'estimated_duration_hours': 4,
            'base_fare': '600.00'
        }
        response = self.client.post('/api/v1/routes/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Route.objects.count(), 2)
    
    def test_search_routes(self):
        """Test searching routes"""
        response = self.client.get('/api/v1/routes/search/?source=Mumbai')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class BookingAPITest(TestCase):
    """Test cases for Booking API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.bus = Bus.objects.create(
            bus_number='BUS001',
            total_seats=50,
            operator_name='Travel Express',
            status='active'
        )
        self.route = Route.objects.create(
            source='Mumbai',
            destination='Pune',
            distance_km=150,
            estimated_duration_hours=3.5,
            base_fare=Decimal('500.00')
        )
        
        now = timezone.now()
        self.schedule = Schedule.objects.create(
            bus=self.bus,
            route=self.route,
            departure_time=now + timedelta(days=1),
            arrival_time=now + timedelta(days=1, hours=3),
            status='scheduled',
            available_seats=50
        )
        
        # Initialize seats
        for i in range(1, 51):
            Seat.objects.create(
                schedule=self.schedule,
                seat_number=i,
                status='available'
            )
    
    def test_create_booking(self):
        """Test creating a booking"""
        data = {
            'schedule': self.schedule.id,
            'passenger_name': 'John Doe',
            'passenger_email': 'john@example.com',
            'passenger_phone': '9876543210',
            'seat_numbers': [1, 2, 3],
            'total_fare': '1500.00'
        }
        response = self.client.post('/api/v1/bookings/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Booking.objects.count(), 1)
    
    def test_double_booking_prevention(self):
        """Test that double booking is prevented"""
        # First booking
        data1 = {
            'schedule': self.schedule.id,
            'passenger_name': 'John Doe',
            'passenger_email': 'john@example.com',
            'passenger_phone': '9876543210',
            'seat_numbers': [1, 2],
            'total_fare': '1000.00'
        }
        response1 = self.client.post('/api/v1/bookings/', data1)
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        
        # Try to book same seat
        data2 = {
            'schedule': self.schedule.id,
            'passenger_name': 'Jane Doe',
            'passenger_email': 'jane@example.com',
            'passenger_phone': '8765432109',
            'seat_numbers': [1, 3],
            'total_fare': '1000.00'
        }
        response2 = self.client.post('/api/v1/bookings/', data2)
        self.assertEqual(response2.status_code, status.HTTP_400_BAD_REQUEST)


class PaymentAPITest(TestCase):
    """Test cases for Payment API endpoints"""
    
    def setUp(self):
        self.client = APIClient()
        self.bus = Bus.objects.create(
            bus_number='BUS001',
            total_seats=50,
            operator_name='Travel Express',
            status='active'
        )
        self.route = Route.objects.create(
            source='Mumbai',
            destination='Pune',
            distance_km=150,
            estimated_duration_hours=3.5,
            base_fare=Decimal('500.00')
        )
        
        now = timezone.now()
        self.schedule = Schedule.objects.create(
            bus=self.bus,
            route=self.route,
            departure_time=now + timedelta(days=1),
            arrival_time=now + timedelta(days=1, hours=3),
            status='scheduled',
            available_seats=50
        )
        
        # Create a booking
        self.booking = Booking.objects.create(
            schedule=self.schedule,
            bus=self.bus,
            passenger_name='John Doe',
            passenger_email='john@example.com',
            passenger_phone='9876543210',
            seat_numbers=[1, 2],
            number_of_seats=2,
            total_fare=Decimal('1000.00'),
            status='pending'
        )
    
    def test_create_payment(self):
        """Test creating a payment"""
        data = {
            'booking': self.booking.id,
            'payment_method': 'credit_card',
            'transaction_id': 'TXN123456789'
        }
        response = self.client.post('/api/v1/payments/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Payment.objects.count(), 1)
