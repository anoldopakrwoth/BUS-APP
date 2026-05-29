from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from buses.models import Bus, Route, Schedule, Seat, Booking, Payment
from decimal import Decimal


class Command(BaseCommand):
    help = 'Populate database with sample data for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Starting database population...'))
        
        # Create Routes
        routes = [
            Route.objects.create(
                source='Mumbai',
                destination='Pune',
                distance_km=150,
                estimated_duration_hours=3.5,
                base_fare=Decimal('500.00')
            ),
            Route.objects.create(
                source='Mumbai',
                destination='Bangalore',
                distance_km=850,
                estimated_duration_hours=15,
                base_fare=Decimal('1200.00')
            ),
            Route.objects.create(
                source='Delhi',
                destination='Agra',
                distance_km=240,
                estimated_duration_hours=4,
                base_fare=Decimal('600.00')
            ),
            Route.objects.create(
                source='Bangalore',
                destination='Chennai',
                distance_km=350,
                estimated_duration_hours=6,
                base_fare=Decimal('800.00')
            ),
        ]
        self.stdout.write(self.style.SUCCESS(f'Created {len(routes)} routes'))
        
        # Create Buses
        buses = [
            Bus.objects.create(
                bus_number='BUS001',
                total_seats=50,
                operator_name='Travel Express',
                status='active'
            ),
            Bus.objects.create(
                bus_number='BUS002',
                total_seats=45,
                operator_name='Journey Comfort',
                status='active'
            ),
            Bus.objects.create(
                bus_number='BUS003',
                total_seats=60,
                operator_name='Express Travels',
                status='active'
            ),
        ]
        self.stdout.write(self.style.SUCCESS(f'Created {len(buses)} buses'))
        
        # Create Schedules
        schedules = []
        now = timezone.now()
        
        for bus in buses:
            for route in routes[:2]:
                departure = now + timedelta(days=1, hours=10)
                arrival = departure + timedelta(hours=route.estimated_duration_hours)
                
                schedule = Schedule.objects.create(
                    bus=bus,
                    route=route,
                    departure_time=departure,
                    arrival_time=arrival,
                    status='scheduled',
                    available_seats=bus.total_seats
                )
                schedules.append(schedule)
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(schedules)} schedules'))
        
        # Initialize seats for each schedule
        for schedule in schedules:
            for seat_num in range(1, schedule.bus.total_seats + 1):
                Seat.objects.create(
                    schedule=schedule,
                    seat_number=seat_num,
                    status='available'
                )
        
        self.stdout.write(self.style.SUCCESS('Initialized all seats'))
        
        # Create sample bookings
        if schedules:
            schedule = schedules[0]
            booking = Booking.objects.create(
                schedule=schedule,
                bus=schedule.bus,
                passenger_name='John Doe',
                passenger_email='john@example.com',
                passenger_phone='9876543210',
                seat_numbers=[1, 2, 3],
                number_of_seats=3,
                total_fare=Decimal('1500.00'),
                status='confirmed'
            )
            
            # Update seat status
            for seat_num in [1, 2, 3]:
                Seat.objects.filter(schedule=schedule, seat_number=seat_num).update(status='booked')
            
            # Create payment
            Payment.objects.create(
                booking=booking,
                amount=booking.total_fare,
                payment_method='credit_card',
                transaction_id='TXN20260529001',
                status='completed',
                paid_at=timezone.now()
            )
            
            self.stdout.write(self.style.SUCCESS('Created sample booking and payment'))
        
        self.stdout.write(self.style.SUCCESS('Database population completed!'))
        self.stdout.write(self.style.SUCCESS(
            '\nYou can now:\n'
            '1. Create a superuser: python manage.py createsuperuser\n'
            '2. Run server: python manage.py runserver\n'
            '3. Access admin: http://localhost:8000/admin/\n'
            '4. Use API: http://localhost:8000/api/v1/\n'
        ))
