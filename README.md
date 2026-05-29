# Bus Booking System Backend

A complete Django REST API backend for a bus booking system with seat management, booking confirmation, and payment processing.

## Features

- **Bus Management**: Create and manage bus information with seat capacity
- **Route Management**: Define routes between locations with pricing
- **Schedule Management**: Create bus schedules with departure/arrival times
- **Seat Management**: Track individual seat availability per bus schedule
- **Booking System**: Book seats with passenger information
- **Payment Processing**: Handle payment transactions for bookings
- **Admin Panel**: Django admin interface for system management

## Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Apply migrations**:
   ```bash
   python manage.py migrate
   ```

3. **Create superuser** (for admin panel):
   ```bash
   python manage.py createsuperuser
   ```

4. **Run development server**:
   ```bash
   python manage.py runserver
   ```

5. **Run the frontend** (in a separate terminal):
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```

The frontend is configured to proxy `/api` requests to the Django backend.

## API Endpoints

### Base URL
```
http://localhost:8000/api/v1/
```

### Buses
- `GET /buses/` - List all buses
- `POST /buses/` - Create a new bus
- `GET /buses/{id}/` - Get bus details
- `PATCH /buses/{id}/` - Update bus
- `DELETE /buses/{id}/` - Delete bus
- `GET /buses/{id}/available_seats/` - Get available seats count
- `GET /buses/{id}/current_location/` - Get current GPS location for a bus
- `POST /buses/{id}/update_location/` - Update current GPS location for a bus

**Update Bus Location Example**:
```json
{
  "latitude": 0.313611,
  "longitude": 32.581111
}
```

Example endpoint:
```
POST /api/v1/buses/1/update_location/
```

**Create Bus Example**:
```json
{
  "bus_number": "BUS001",
  "total_seats": 50,
  "operator_name": "Travel Express",
  "status": "active"
}
```

### Routes
- `GET /routes/` - List all routes
- `POST /routes/` - Create a new route
- `GET /routes/{id}/` - Get route details
- `GET /routes/search/` - Search routes by source/destination

**Create Route Example**:
```json
{
  "source": "Mumbai",
  "destination": "Pune",
  "distance_km": 150,
  "estimated_duration_hours": 3.5,
  "base_fare": "500.00"
}
```

**Search Routes**:
```
GET /routes/search/?source=Mumbai&destination=Pune
```

### Schedules
- `GET /schedules/` - List all schedules
- `POST /schedules/` - Create a new schedule
- `GET /schedules/{id}/` - Get schedule details
- `GET /schedules/available_schedules/` - Get available schedules
- `GET /schedules/{id}/seats/` - Get seat details for schedule
- `POST /schedules/{id}/initialize_seats/` - Initialize seats for schedule

**Create Schedule Example**:
```json
{
  "bus": 1,
  "route": 1,
  "departure_time": "2026-05-30T10:00:00Z",
  "arrival_time": "2026-05-30T13:30:00Z",
  "status": "scheduled",
  "available_seats": 50
}
```

**Filter Schedules**:
```
GET /schedules/?source=Mumbai&destination=Pune&departure_date=2026-05-30
```

### Seats
- `GET /seats/` - List all seats
- `GET /seats/{id}/` - Get seat details
- `PATCH /seats/{id}/` - Update seat status

**Seat Status Options**: `available`, `booked`, `blocked`

### Bookings
- `GET /bookings/` - List all bookings
- `POST /bookings/` - Create a new booking
- `GET /bookings/{id}/` - Get booking details
- `POST /bookings/{id}/confirm/` - Confirm booking
- `POST /bookings/{id}/cancel/` - Cancel booking
- `GET /bookings/search/` - Search bookings by ID or email

**Create Booking Example**:
```json
{
  "schedule": 1,
  "passenger_name": "John Doe",
  "passenger_email": "john@example.com",
  "passenger_phone": "9876543210",
  "seat_numbers": [1, 2, 3],
  "total_fare": "1500.00"
}
```

**Search Bookings**:
```
GET /bookings/search/?booking_id=BUS-20260529-ABC12345
GET /bookings/search/?email=john@example.com
```

**Confirm Booking**:
```
POST /bookings/{id}/confirm/
```

**Cancel Booking**:
```
POST /bookings/{id}/cancel/
```

### Payments
- `GET /payments/` - List all payments
- `POST /payments/` - Create a payment
- `GET /payments/{id}/` - Get payment details
- `GET /payments/booking_payment/` - Get payment for a booking

**Create Payment Example**:
```json
{
  "booking": 1,
  "payment_method": "credit_card",
  "transaction_id": "TXN123456789"
}
```

**Payment Methods**: `credit_card`, `debit_card`, `upi`, `net_banking`

**Get Booking Payment**:
```
GET /payments/booking_payment/?booking_id=BUS-20260529-ABC12345
```

## Database Models

### Bus
- `bus_number` - Unique bus identifier
- `total_seats` - Total number of seats
- `operator_name` - Bus operator name
- `status` - active/inactive/maintenance
- `created_at` - Creation timestamp

### Route
- `source` - Starting location
- `destination` - Ending location
- `distance_km` - Route distance in kilometers
- `estimated_duration_hours` - Estimated travel time
- `base_fare` - Base fare for the route

### Schedule
- `bus` - FK to Bus
- `route` - FK to Route
- `departure_time` - Departure time/date
- `arrival_time` - Arrival time/date
- `status` - scheduled/running/completed/cancelled
- `available_seats` - Total available seats

### Seat
- `schedule` - FK to Schedule
- `seat_number` - Seat number (1 to total_seats)
- `status` - available/booked/blocked

### Booking
- `booking_id` - Unique booking reference
- `schedule` - FK to Schedule
- `bus` - FK to Bus
- `passenger_name` - Passenger name
- `passenger_email` - Passenger email
- `passenger_phone` - Passenger phone
- `seat_numbers` - JSON array of booked seat numbers
- `number_of_seats` - Count of seats booked
- `total_fare` - Total fare amount
- `status` - pending/confirmed/cancelled
- `payment_status` - unpaid/paid/refunded

### Payment
- `booking` - OneToOne FK to Booking
- `amount` - Payment amount
- `payment_method` - credit_card/debit_card/upi/net_banking
- `transaction_id` - Unique transaction ID
- `status` - pending/completed/failed
- `paid_at` - Payment completion timestamp

## Workflow Example

1. **Create a Route**:
   ```
   POST /api/v1/routes/
   {
     "source": "Mumbai",
     "destination": "Pune",
     "distance_km": 150,
     "estimated_duration_hours": 3.5,
     "base_fare": "500.00"
   }
   ```

2. **Create a Bus**:
   ```
   POST /api/v1/buses/
   {
     "bus_number": "BUS001",
     "total_seats": 50,
     "operator_name": "Travel Express",
     "status": "active"
   }
   ```

3. **Create a Schedule**:
   ```
   POST /api/v1/schedules/
   {
     "bus": 1,
     "route": 1,
     "departure_time": "2026-05-30T10:00:00Z",
     "arrival_time": "2026-05-30T13:30:00Z",
     "status": "scheduled",
     "available_seats": 50
   }
   ```

4. **Initialize Seats** (auto-creates all seat records):
   ```
   POST /api/v1/schedules/1/initialize_seats/
   ```

5. **Create a Booking**:
   ```
   POST /api/v1/bookings/
   {
     "schedule": 1,
     "passenger_name": "John Doe",
     "passenger_email": "john@example.com",
     "passenger_phone": "9876543210",
     "seat_numbers": [1, 2, 3],
     "total_fare": "1500.00"
   }
   ```

6. **Process Payment**:
   ```
   POST /api/v1/payments/
   {
     "booking": 1,
     "payment_method": "credit_card",
     "transaction_id": "TXN123456789"
   }
   ```

7. **Confirm Booking**:
   ```
   POST /api/v1/bookings/1/confirm/
   ```

## Admin Panel

Access the Django admin at `http://localhost:8000/admin/`

Manage:
- Buses
- Routes
- Schedules
- Seats
- Bookings
- Payments

## Response Format

All API responses follow standard JSON format:

**Success Response** (200 OK):
```json
{
  "id": 1,
  "bus_number": "BUS001",
  "total_seats": 50,
  "operator_name": "Travel Express",
  "status": "active",
  "available_seats": 47
}
```

**Error Response** (400 Bad Request):
```json
{
  "error": "Seat 5 is already booked."
}
```

## Technologies Used

- **Django 6.0.5** - Web framework
- **Django REST Framework 3.14.0** - API framework
- **SQLite** - Default database

## Future Enhancements

- JWT Authentication
- Email notifications
- Advanced filtering and search
- Payment gateway integration
- User authentication and profiles
- Booking history and receipts
- Real-time seat availability
- Reviews and ratings
- Cancellation policies

## License

This project is open source and available under the MIT License.
