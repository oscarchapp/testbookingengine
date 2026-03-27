from django.test import TestCase
from datetime import date, timedelta
from ..models import Room, Room_type, Booking, Customer
from ..services.dashboard_service import get_dashboard_data


class OccupancyRateTest(TestCase):

    def setUp(self):
        room_type = Room_type.objects.create(name="Suite", price=100, max_guests=2)
        self.customer = Customer.objects.create(name="Test", email="t@t.com", phone="123")
        self.room1 = Room.objects.create(name="R1", description="", room_type=room_type)
        self.room2 = Room.objects.create(name="R2", description="", room_type=room_type)
        self.today = date.today()

    def _make_booking(self, room, state, code, checkin=None, checkout=None):
        return Booking.objects.create(
            room=room,
            customer=self.customer,
            state=state,
            checkin=checkin or self.today,
            checkout=checkout or self.today + timedelta(days=1),
            guests=1,
            total=100,
            code=code,
        )

    def test_occupancy_rate_with_active_booking(self):
        """2 habitaciones, 1 activa hoy → 50%"""
        self._make_booking(self.room1, Booking.NEW, "BOOK0001")
        data = get_dashboard_data()
        self.assertAlmostEqual(data['occupancy_rate'], 50.0)

    def test_cancelled_bookings_excluded_from_rate(self):
        """Las canceladas no cuentan"""
        self._make_booking(self.room1, Booking.DELETED, "BOOK0002")
        data = get_dashboard_data()
        self.assertEqual(data['occupancy_rate'], 0.0)

    def test_past_bookings_excluded_from_rate(self):
        """Reservas con checkout pasado no cuentan"""
        self._make_booking(
            self.room1, Booking.NEW, "BOOK0003",
            checkin=self.today - timedelta(days=3),
            checkout=self.today - timedelta(days=1),
        )
        data = get_dashboard_data()
        self.assertEqual(data['occupancy_rate'], 0.0)

    def test_future_bookings_excluded_from_rate(self):
        """Reservas que aún no han empezado no cuentan"""
        self._make_booking(
            self.room1, Booking.NEW, "BOOK0004",
            checkin=self.today + timedelta(days=1),
            checkout=self.today + timedelta(days=3),
        )
        data = get_dashboard_data()
        self.assertEqual(data['occupancy_rate'], 0.0)

    def test_occupancy_rate_100_percent(self):
        """Todas las habitaciones activas hoy → 100%"""
        self._make_booking(self.room1, Booking.NEW, "BOOK0005")
        self._make_booking(self.room2, Booking.NEW, "BOOK0006")
        data = get_dashboard_data()
        self.assertAlmostEqual(data['occupancy_rate'], 100.0)

    def test_occupancy_rate_no_rooms(self):
        """Sin habitaciones no hay división por cero"""
        Room.objects.all().delete()
        data = get_dashboard_data()
        self.assertEqual(data['occupancy_rate'], 0)
