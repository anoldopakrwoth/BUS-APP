import React, { useEffect, useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import {
  Armchair,
  ArrowRight,
  Bus,
  CalendarDays,
  CheckCircle2,
  CreditCard,
  Loader2,
  Mail,
  MapPinned,
  Phone,
  RefreshCcw,
  TicketCheck,
  User,
} from 'lucide-react';
import './styles.css';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
const NILESTAR_IMAGE_URL = 'https://safaribay.net/wp-content/uploads/2022/05/Nile-Star-Bus-Uganda.jpg';

const routeOptions = [
  {
    id: 'kampala-paidha',
    source: 'Kampala',
    destination: 'Paidha',
    fallbackFare: 65000,
    stops: ['Kampala', 'Karuma', 'Pakwach', 'Nebbi', 'Paidha'],
    note: 'West Nile service through Nebbi',
  },
  {
    id: 'kampala-arua',
    source: 'Kampala',
    destination: 'Arua',
    fallbackFare: 60000,
    stops: ['Kampala', 'Karuma', 'Pakwach', 'Arua'],
    note: 'Direct city terminal service',
  },
];

const EMPTY_LOCATION = {
  latitude: null,
  longitude: null,
  updated_at: null,
};

const initialForm = {
  passenger_name: '',
  passenger_email: '',
  passenger_phone: '',
  payment_method: 'credit_card',
};

function normalizeList(payload) {
  if (Array.isArray(payload)) {
    return payload;
  }
  return payload?.results || [];
}

async function apiFetch(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
  });

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`;
    try {
      const data = await response.json();
      message = data.error || data.detail || JSON.stringify(data);
    } catch {
      message = response.statusText || message;
    }
    throw new Error(message);
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

function formatMoney(value) {
  const numberValue = Number(value || 0);
  return new Intl.NumberFormat('en-UG', {
    style: 'currency',
    currency: 'UGX',
    maximumFractionDigits: 0,
  }).format(numberValue);
}

function formatTime(value) {
  if (!value) {
    return '--:--';
  }
  return new Intl.DateTimeFormat('en-UG', {
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(value));
}

function formatDate(value) {
  if (!value) {
    return 'Choose schedule';
  }
  return new Intl.DateTimeFormat('en-UG', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
  }).format(new Date(value));
}

function getSeatStatus(seat) {
  return seat.status || 'available';
}

function App() {
  const [routeList, setRouteList] = useState(routeOptions);
  const [activeRouteId, setActiveRouteId] = useState(routeOptions[0].id);
  const [schedules, setSchedules] = useState([]);
  const [selectedScheduleId, setSelectedScheduleId] = useState('');
  const [seats, setSeats] = useState([]);
  const [selectedSeats, setSelectedSeats] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [ticket, setTicket] = useState(null);
  const [loading, setLoading] = useState(false);
  const [routeLoading, setRouteLoading] = useState(false);
  const [booking, setBooking] = useState(false);
  const [error, setError] = useState('');

  const activeRoute = useMemo(
    () => routeList.find((route) => String(route.id) === String(activeRouteId)) || routeOptions[0],
    [activeRouteId, routeList],
  );

  const selectedSchedule = useMemo(
    () => schedules.find((schedule) => String(schedule.id) === String(selectedScheduleId)),
    [schedules, selectedScheduleId],
  );

  const fare = Number(selectedSchedule?.route_details?.base_fare || activeRoute.base_fare || activeRoute.fallbackFare || 0);
  const totalFare = fare * selectedSeats.length;

  useEffect(() => {
    loadRoutes();
  }, []);

  useEffect(() => {
    loadSchedules(activeRoute);
  }, [activeRouteId, routeList]);

  useEffect(() => {
    if (selectedSchedule) {
      loadSeats(selectedSchedule);
    } else {
      setSeats([]);
      setSelectedSeats([]);
    }
  }, [selectedScheduleId, schedules]);

  async function loadSchedules(route, options = {}) {
    if (!route) {
      setSchedules([]);
      setSelectedScheduleId('');
      return;
    }

    setLoading(true);
    setError('');
    if (!options.preserveTicket) {
      setTicket(null);
    }
    setSelectedSeats([]);
    try {
      const params = new URLSearchParams({
        source: route.source,
        destination: route.destination,
      });
      const data = await apiFetch(`/schedules/available_schedules/?${params.toString()}`);
      const nextSchedules = normalizeList(data);
      setSchedules(nextSchedules);
      setSelectedScheduleId(nextSchedules[0]?.id ? String(nextSchedules[0].id) : '');
    } catch (err) {
      setSchedules([]);
      setSelectedScheduleId('');
      setError(`Could not load schedules. ${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  async function loadRoutes() {
    setRouteLoading(true);
    try {
      const data = await apiFetch('/routes/');
      if (Array.isArray(data) && data.length) {
        const formattedRoutes = data.map((route) => ({
          id: String(route.id),
          source: route.source,
          destination: route.destination,
          base_fare: Number(route.base_fare),
          note: `${route.source} to ${route.destination}`,
          stops: [route.source, route.destination],
        }));
        setRouteList(formattedRoutes);
        setActiveRouteId(String(formattedRoutes[0].id));
      }
    } catch (err) {
      console.warn('Could not load route list:', err.message);
    } finally {
      setRouteLoading(false);
    }
  }

  async function loadSeats(schedule) {
    setSelectedSeats([]);
    setError('');
    if (schedule.seats?.length) {
      setSeats(schedule.seats);
      return;
    }

    try {
      const data = await apiFetch(`/schedules/${schedule.id}/seats/`);
      setSeats(normalizeList(data));
    } catch (err) {
      setSeats([]);
      setError(`Could not load seats. ${err.message}`);
    }
  }

  function updateForm(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }

  function toggleSeat(seat) {
    if (getSeatStatus(seat) !== 'available') {
      return;
    }
    setSelectedSeats((current) => {
      if (current.includes(seat.seat_number)) {
        return current.filter((seatNumber) => seatNumber !== seat.seat_number);
      }
      return [...current, seat.seat_number].sort((a, b) => a - b);
    });
  }

  async function submitBooking(event) {
    event.preventDefault();
    setError('');
    setTicket(null);

    if (!selectedSchedule) {
      setError('Choose a schedule before booking.');
      return;
    }

    if (!selectedSeats.length) {
      setError('Select at least one available seat.');
      return;
    }

    setBooking(true);
    try {
      const bookingData = await apiFetch('/bookings/', {
        method: 'POST',
        body: JSON.stringify({
          schedule: selectedSchedule.id,
          passenger_name: form.passenger_name.trim(),
          passenger_email: form.passenger_email.trim(),
          passenger_phone: form.passenger_phone.trim(),
          seat_numbers: selectedSeats,
          number_of_seats: selectedSeats.length,
          total_fare: totalFare.toFixed(2),
        }),
      });

      const paymentData = await apiFetch('/payments/', {
        method: 'POST',
        body: JSON.stringify({
          booking: bookingData.id,
          payment_method: form.payment_method,
          transaction_id: `TXN-${Date.now()}`,
        }),
      });

      setTicket({
        ...bookingData,
        payment_details: paymentData,
        route: activeRoute,
        schedule: selectedSchedule,
      });
      setForm(initialForm);
      await loadSchedules(activeRoute, { preserveTicket: true });
    } catch (err) {
      setError(`Booking failed. ${err.message}`);
    } finally {
      setBooking(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="topbar" aria-label="Booking header">
        <div className="brand-lockup">
          <span className="brand-mark" aria-hidden="true">
            <Bus size={26} />
          </span>
          <div>
            <p>Nilestar</p>
            <h1>Bus Booking Ticket</h1>
          </div>
        </div>
        <button className="icon-button" type="button" onClick={() => loadSchedules(activeRoute)} title="Refresh schedules">
          <RefreshCcw size={18} />
        </button>
      </section>

      <section className="booking-layout">
        <div className="visual-panel">
          <img src={NILESTAR_IMAGE_URL} alt="Yellow and green Nile Star bus" />
          <div className="route-tabs" role="tablist" aria-label="Nilestar routes">
            {(routeLoading ? routeOptions : routeList).map((route) => (
              <button
                key={route.id}
                type="button"
                className={`route-tab ${String(route.id) === String(activeRouteId) ? 'active' : ''}`}
                onClick={() => setActiveRouteId(String(route.id))}
              >
                <MapPinned size={17} />
                <span>{route.source}</span>
                <ArrowRight size={15} />
                <span>{route.destination}</span>
              </button>
            ))}
          </div>
          <div className="direction-board">
            {(routeLoading ? routeOptions : routeList).map((route) => (
              <article key={route.id} className={`direction-card ${String(route.id) === String(activeRouteId) ? 'highlight' : ''}`}>
                <div className="direction-title">
                  <strong>{route.source} to {route.destination}</strong>
                  <span>{route.note || `${route.source} to ${route.destination}`}</span>
                </div>
                <div className="stop-line" aria-label={`${route.source} to ${route.destination} direction`}>
                  {(route.stops || [route.source, route.destination]).map((stop, index) => (
                    <React.Fragment key={stop}>
                      <span className="stop">{stop}</span>
                      {index < (route.stops || [route.source, route.destination]).length - 1 && <ArrowRight size={14} />}
                    </React.Fragment>
                  ))}
                </div>
              </article>
            ))}
          </div>
        </div>

        <form className="booking-panel" onSubmit={submitBooking}>
          <div className="panel-heading">
            <div>
              <p>Route</p>
              <h2>{activeRoute.source} to {activeRoute.destination}</h2>
            </div>
            <span className="fare-pill">{formatMoney(fare)}</span>
          </div>

          {error && <div className="notice error">{error}</div>}
          {ticket && <Ticket ticket={ticket} />}

          <label className="field">
            <span><CalendarDays size={16} /> Departure</span>
            <select value={selectedScheduleId} onChange={(event) => setSelectedScheduleId(event.target.value)} disabled={loading}>
              {loading && <option>Loading schedules...</option>}
              {!loading && !schedules.length && <option value="">No schedule available</option>}
              {!loading && schedules.map((schedule) => (
                <option key={schedule.id} value={schedule.id}>
                  {formatDate(schedule.departure_time)} at {formatTime(schedule.departure_time)}
                </option>
              ))}
            </select>
          </label>

          <div className="trip-strip">
            <div>
              <span>Depart</span>
              <strong>{formatTime(selectedSchedule?.departure_time)}</strong>
            </div>
            <ArrowRight size={18} />
            <div>
              <span>Arrive</span>
              <strong>{formatTime(selectedSchedule?.arrival_time)}</strong>
            </div>
            <div>
              <span>Seats left</span>
              <strong>{selectedSchedule?.remaining_seats ?? 0}</strong>
            </div>
          </div>
          <section className="tracking-section" aria-label="Bus GPS tracking">
            <div className="section-title">
              <span><MapPinned size={16} /> Bus GPS</span>
              <strong>Real-time location</strong>
            </div>
            {(selectedSchedule?.bus_details?.current_latitude != null && selectedSchedule?.bus_details?.current_longitude != null) ? (
              <div className="tracking-card">
                <p>Bus <strong>{selectedSchedule.bus_details.bus_number}</strong> is currently tracked at:</p>
                <strong>{selectedSchedule.bus_details.current_latitude}, {selectedSchedule.bus_details.current_longitude}</strong>
                <span>{selectedSchedule.bus_details.location_updated_at ? new Date(selectedSchedule.bus_details.location_updated_at).toLocaleString() : 'Recently updated'}</span>
                <a
                  href={`https://www.openstreetmap.org/?mlat=${selectedSchedule.bus_details.current_latitude}&mlon=${selectedSchedule.bus_details.current_longitude}#map=12/${selectedSchedule.bus_details.current_latitude}/${selectedSchedule.bus_details.current_longitude}`}
                  target="_blank"
                  rel="noreferrer"
                >Open live location</a>
              </div>
            ) : (
              <div className="tracking-card empty">
                Bus location is not available yet. Admin can update location in the backend admin panel or via the bus location API.
              </div>
            )}
          </section>

          <section className="seat-section" aria-label="Seat selection">
            <div className="section-title">
              <span><Armchair size={16} /> Seats</span>
              <strong>{selectedSeats.length} selected</strong>
            </div>
            <div className="seat-grid">
              {loading ? (
                <span className="loading-inline"><Loader2 size={18} /> Loading seats</span>
              ) : seats.length ? (
                seats.map((seat) => {
                  const status = getSeatStatus(seat);
                  const selected = selectedSeats.includes(seat.seat_number);
                  return (
                    <button
                      key={seat.id || seat.seat_number}
                      type="button"
                      className={`seat ${status} ${selected ? 'selected' : ''}`}
                      onClick={() => toggleSeat(seat)}
                      disabled={status !== 'available'}
                      title={`Seat ${seat.seat_number} ${selected ? 'selected' : status}`}
                    >
                      {seat.seat_number}
                    </button>
                  );
                })
              ) : (
                <span className="empty-inline">No seat map for this schedule</span>
              )}
            </div>
            <div className="seat-legend">
              <span><i className="legend available" />Available</span>
              <span><i className="legend selected" />Selected</span>
              <span><i className="legend booked" />Booked</span>
            </div>
          </section>

          <div className="passenger-grid">
            <label className="field">
              <span><User size={16} /> Passenger name</span>
              <input name="passenger_name" value={form.passenger_name} onChange={updateForm} required />
            </label>
            <label className="field">
              <span><Mail size={16} /> Email</span>
              <input name="passenger_email" type="email" value={form.passenger_email} onChange={updateForm} required />
            </label>
            <label className="field">
              <span><Phone size={16} /> Phone</span>
              <input name="passenger_phone" value={form.passenger_phone} onChange={updateForm} required />
            </label>
            <label className="field">
              <span><CreditCard size={16} /> Payment</span>
              <select name="payment_method" value={form.payment_method} onChange={updateForm}>
                <option value="credit_card">Card payment</option>
                <option value="debit_card">Debit card</option>
                <option value="net_banking">Bank transfer</option>
                <option value="upi">Mobile payment</option>
              </select>
            </label>
          </div>

          <div className="checkout-bar">
            <div>
              <span>Total</span>
              <strong>{formatMoney(totalFare)}</strong>
            </div>
            <button className="primary-button" type="submit" disabled={booking || !selectedSchedule || !selectedSeats.length}>
              {booking ? <Loader2 className="spin" size={18} /> : <TicketCheck size={18} />}
              Book ticket
            </button>
          </div>
        </form>
      </section>
    </main>
  );
}

function Ticket({ ticket }) {
  const status = ticket.payment_details?.status === 'completed' ? 'Paid' : ticket.status;
  return (
    <article className="ticket-card">
      <div className="ticket-top">
        <span><CheckCircle2 size={18} /> Ticket ready</span>
        <strong>{ticket.booking_id}</strong>
      </div>
      <div className="ticket-details">
        <span>{ticket.passenger_name}</span>
        <span>{ticket.route.source} to {ticket.route.destination}</span>
        <span>Seats {ticket.seat_numbers.join(', ')}</span>
        <span>{status}</span>
      </div>
    </article>
  );
}

createRoot(document.getElementById('root')).render(<App />);
