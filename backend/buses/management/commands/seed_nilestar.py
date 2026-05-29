from datetime import datetime, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from buses.models import Bus, Route, Schedule, Seat


class Command(BaseCommand):
    help = 'Seed Nilestar Kampala to Paidha and Kampala to Arua booking data'

    def handle(self, *args, **options):
        routes = [
            {
                'source': 'Kampala',
                'destination': 'Paidha',
                'distance_km': 430,
                'estimated_duration_hours': 10.5,
                'base_fare': Decimal('65000.00'),
                'bus_number': 'NILESTAR-PDH-01',
                'departures': [time(6, 0), time(20, 0)],
            },
            {
                'source': 'Kampala',
                'destination': 'Arua',
                'distance_km': 475,
                'estimated_duration_hours': 9.5,
                'base_fare': Decimal('60000.00'),
                'bus_number': 'NILESTAR-ARU-01',
                'departures': [time(7, 0), time(18, 0)],
            },
        ]

        created_schedules = 0
        initialized_seats = 0
        today = timezone.localdate()

        for route_data in routes:
            route, _ = Route.objects.update_or_create(
                source=route_data['source'],
                destination=route_data['destination'],
                defaults={
                    'distance_km': route_data['distance_km'],
                    'estimated_duration_hours': route_data['estimated_duration_hours'],
                    'base_fare': route_data['base_fare'],
                },
            )
            bus, _ = Bus.objects.update_or_create(
                bus_number=route_data['bus_number'],
                defaults={
                    'total_seats': 45,
                    'operator_name': 'Nilestar Bus',
                    'status': 'active',
                },
            )

            for day_offset in range(1, 4):
                service_date = today + timedelta(days=day_offset)
                for departure_time in route_data['departures']:
                    departure = timezone.make_aware(datetime.combine(service_date, departure_time))
                    arrival = departure + timedelta(hours=route.estimated_duration_hours)
                    schedule, created = Schedule.objects.update_or_create(
                        bus=bus,
                        route=route,
                        departure_time=departure,
                        defaults={
                            'arrival_time': arrival,
                            'status': 'scheduled',
                            'available_seats': bus.total_seats,
                        },
                    )
                    if created:
                        created_schedules += 1

                    for seat_number in range(1, bus.total_seats + 1):
                        _, seat_created = Seat.objects.get_or_create(
                            schedule=schedule,
                            seat_number=seat_number,
                            defaults={'status': 'available'},
                        )
                        if seat_created:
                            initialized_seats += 1

        self.stdout.write(self.style.SUCCESS('Nilestar seed data is ready.'))
        self.stdout.write(self.style.SUCCESS(f'Created schedules: {created_schedules}'))
        self.stdout.write(self.style.SUCCESS(f'Initialized seats: {initialized_seats}'))
