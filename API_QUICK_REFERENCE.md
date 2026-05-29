# Bus Booking API - Quick Reference Guide

## Base URL
```
http://localhost:8000/api/v1/
```

## Authentication
Currently open (AllowAny permission). Update as needed in `settings.py` for production.

## Response Format
All responses are JSON with status codes:
- 200: OK
- 201: Created
- 204: No Content
- 400: Bad Request
- 404: Not Found
- 500: Server Error

---

## API Endpoints Quick Reference

### 🚌 BUSES
```
GET    /buses/                          # List all buses
POST   /buses/                          # Create bus
GET    /buses/{id}/                     # Get bus details
PATCH  /buses/{id}/                     # Update bus
DELETE /buses/{id}/                     # Delete bus
GET    /buses/{id}/available_seats/     # Get available seats count
```

### 🛣️ ROUTES
```
GET    /routes/                         # List all routes
POST   /routes/                         # Create route
GET    /routes/{id}/                    # Get route details
PATCH  /routes/{id}/                    # Update route
DELETE /routes/{id}/                    # Delete route
GET    /routes/search/?source=...&destination=...  # Search routes
```

### 📅 SCHEDULES
```
GET    /schedules/                      # List schedules
POST   /schedules/                      # Create schedule
GET    /schedules/{id}/                 # Get schedule details
PATCH  /schedules/{id}/                 # Update schedule
DELETE /schedules/{id}/                 # Delete schedule
GET    /schedules/available_schedules/  # Get available schedules only
GET    /schedules/{id}/seats/           # Get all seats for schedule
POST   /schedules/{id}/initialize_seats/  # Initialize all seats
```

Filter parameters for schedules:
```
?source=Mumbai
?destination=Pune
?departure_date=2026-05-30
```

### 💺 SEATS
```
GET    /seats/                          # List all seats
GET    /seats/{id}/                     # Get seat details
PATCH  /seats/{id}/                     # Update seat status
```

Seat status values: `available`, `booked`, `blocked`

### 📝 BOOKINGS
```
GET    /bookings/                       # List all bookings
POST   /bookings/                       # Create booking
GET    /bookings/{id}/                  # Get booking details
PATCH  /bookings/{id}/                  # Update booking
DELETE /bookings/{id}/                  # Delete booking
POST   /bookings/{id}/confirm/          # Confirm booking
POST   /bookings/{id}/cancel/           # Cancel booking
GET    /bookings/search/?booking_id=... # Search by booking ID
GET    /bookings/search/?email=...      # Search by email
```

### 💳 PAYMENTS
```
GET    /payments/                       # List all payments
POST   /payments/                       # Create payment
GET    /payments/{id}/                  # Get payment details
GET    /payments/booking_payment/?booking_id=...  # Get payment for booking
```

---

## Complete Workflow Example

### Step 1: Create a Route
```bash
curl -X POST http://localhost:8000/api/v1/routes/ \
  -H "Content-Type: application/json" \
  -d '{
    "source": "Mumbai",
    "destination": "Pune",
    "distance_km": 150,
    "estimated_duration_hours": 3.5,
    "base_fare": "500.00"
  }'
```

### Step 2: Create a Bus
```bash
curl -X POST http://localhost:8000/api/v1/buses/ \
  -H "Content-Type: application/json" \
  -d '{
    "bus_number": "BUS001",
    "total_seats": 50,
    "operator_name": "Travel Express",
    "status": "active"
  }'
```

### Step 3: Create a Schedule
```bash
curl -X POST http://localhost:8000/api/v1/schedules/ \
  -H "Content-Type: application/json" \
  -d '{
    "bus": 1,
    "route": 1,
    "departure_time": "2026-05-30T10:00:00Z",
    "arrival_time": "2026-05-30T13:30:00Z",
    "status": "scheduled",
    "available_seats": 50
  }'
```

### Step 4: Initialize Seats (Creates seats 1-50)
```bash
curl -X POST http://localhost:8000/api/v1/schedules/1/initialize_seats/
```

### Step 5: Create a Booking
```bash
curl -X POST http://localhost:8000/api/v1/bookings/ \
  -H "Content-Type: application/json" \
  -d '{
    "schedule": 1,
    "passenger_name": "John Doe",
    "passenger_email": "john@example.com",
    "passenger_phone": "9876543210",
    "seat_numbers": [1, 2, 3],
    "total_fare": "1500.00"
  }'
```

### Step 6: Process Payment
```bash
curl -X POST http://localhost:8000/api/v1/payments/ \
  -H "Content-Type: application/json" \
  -d '{
    "booking": 1,
    "payment_method": "credit_card",
    "transaction_id": "TXN123456789"
  }'
```

Payment automatically confirms the booking!

### Step 7: Verify Booking
```bash
curl http://localhost:8000/api/v1/bookings/1/
```

---

## Key Data Objects

### Bus Object
```json
{
  "id": 1,
  "bus_number": "BUS001",
  "total_seats": 50,
  "operator_name": "Travel Express",
  "status": "active",
  "available_seats": 47,
  "created_at": "2026-05-29T10:00:00Z"
}
```

### Route Object
```json
{
  "id": 1,
  "source": "Mumbai",
  "destination": "Pune",
  "distance_km": 150,
  "estimated_duration_hours": 3.5,
  "base_fare": "500.00",
  "created_at": "2026-05-29T10:00:00Z"
}
```

### Schedule Object
```json
{
  "id": 1,
  "bus": 1,
  "bus_details": {...},
  "route": 1,
  "route_details": {...},
  "departure_time": "2026-05-30T10:00:00Z",
  "arrival_time": "2026-05-30T13:30:00Z",
  "status": "scheduled",
  "available_seats": 50,
  "remaining_seats": 47,
  "seats": [{...}, {...}],
  "created_at": "2026-05-29T10:00:00Z"
}
```

### Seat Object
```json
{
  "id": 1,
  "seat_number": 1,
  "status": "available",
  "created_at": "2026-05-29T10:00:00Z"
}
```

### Booking Object
```json
{
  "id": 1,
  "booking_id": "BUS-20260529-ABC12345",
  "schedule": 1,
  "passenger_name": "John Doe",
  "passenger_email": "john@example.com",
  "passenger_phone": "9876543210",
  "seat_numbers": [1, 2, 3],
  "number_of_seats": 3,
  "total_fare": "1500.00",
  "status": "confirmed",
  "payment_status": "paid",
  "booking_date": "2026-05-29T10:00:00Z"
}
```

### Payment Object
```json
{
  "id": 1,
  "booking": 1,
  "amount": "1500.00",
  "payment_method": "credit_card",
  "transaction_id": "TXN123456789",
  "status": "completed",
  "paid_at": "2026-05-29T10:05:00Z",
  "created_at": "2026-05-29T10:00:00Z"
}
```

---

## Common Error Responses

### Seat Already Booked
```json
{
  "error": "Seat 5 is already booked."
}
```

### Invalid Seat Number
```json
{
  "error": "Invalid seat number 100."
}
```

### Booking Already Confirmed
```json
{
  "error": "Booking is already confirmed."
}
```

### Booking Not Found
```json
{
  "error": "Not found."
}
```

---

## Testing Tips

1. **Postman**: Import API collection and test all endpoints
2. **curl**: Use the curl examples above
3. **Python requests**: 
```python
import requests
response = requests.get('http://localhost:8000/api/v1/buses/')
print(response.json())
```

4. **Django Shell**:
```bash
python manage.py shell
from buses.models import Bus, Booking
buses = Bus.objects.all()
```

5. **Admin Panel**: 
   - Login at `/admin/`
   - Manage all data visually
   - Create test data

---

## Pagination

Default page size: 10 items

```
GET /buses/?page=1
GET /buses/?page=2
```

---

## Search & Filter

### Routes Search
```
GET /routes/search/?source=Mumbai
GET /routes/search/?destination=Pune
GET /routes/search/?source=Mumbai&destination=Pune
```

### Schedules Filter
```
GET /schedules/?source=Mumbai
GET /schedules/?destination=Pune
GET /schedules/?departure_date=2026-05-30
GET /schedules/?source=Mumbai&departure_date=2026-05-30
```

### Bookings Search
```
GET /bookings/search/?booking_id=BUS-20260529-ABC12345
GET /bookings/search/?email=john@example.com
```

---

## Useful Admin URLs

```
/admin/                          # Admin dashboard
/admin/buses/bus/               # Manage buses
/admin/buses/route/             # Manage routes
/admin/buses/schedule/          # Manage schedules
/admin/buses/seat/              # Manage seats
/admin/buses/booking/           # Manage bookings
/admin/buses/payment/           # Manage payments
```

---

## Status Values Reference

### Bus Status
- `active` - Bus is operational
- `inactive` - Bus is not in service
- `maintenance` - Bus is under maintenance

### Schedule Status
- `scheduled` - Upcoming departure
- `running` - Currently traveling
- `completed` - Trip completed
- `cancelled` - Trip cancelled

### Seat Status
- `available` - Seat can be booked
- `booked` - Seat is reserved
- `blocked` - Seat is unavailable (blocked by system)

### Booking Status
- `pending` - Awaiting confirmation/payment
- `confirmed` - Booking is confirmed
- `cancelled` - Booking is cancelled

### Payment Status
- `unpaid` - Payment not received
- `paid` - Payment received
- `refunded` - Payment refunded

---

## Production Checklist

- [ ] Update SECRET_KEY in settings.py
- [ ] Set DEBUG = False
- [ ] Configure ALLOWED_HOSTS
- [ ] Add authentication (JWT/OAuth)
- [ ] Set up CORS if needed
- [ ] Configure email for notifications
- [ ] Set up proper database (PostgreSQL)
- [ ] Enable HTTPS
- [ ] Add rate limiting
- [ ] Set up logging
- [ ] Configure payment gateway
- [ ] Add API versioning

---

**For detailed API documentation, see README.md**
