import uuid
from datetime import date

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Booking, Customer, Room, Room_type

# Override WhiteNoise manifest storage so tests don't require collectstatic
PLAIN_STORAGE = "django.contrib.staticfiles.storage.StaticFilesStorage"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_room_type(name="Individual", price=20.0, max_guests=1):
    return Room_type.objects.create(name=name, price=price, max_guests=max_guests)


def make_room(room_type, name="Room 1.1", description=""):
    return Room.objects.create(room_type=room_type, name=name, description=description)


def make_customer(name="Test Guest", email="guest@test.com", phone="123456789"):
    return Customer.objects.create(name=name, email=email, phone=phone)


def make_booking(room, state=Booking.NEW, checkin=None, checkout=None):
    return Booking.objects.create(
        room=room,
        customer=make_customer(),
        state=state,
        checkin=checkin or date(2022, 6, 1),
        checkout=checkout or date(2022, 6, 5),
        guests=1,
        total=100.0,
        code=uuid.uuid4().hex[:8].upper(),
    )


# ---------------------------------------------------------------------------
# Task 2 — Dashboard occupancy widget
# ---------------------------------------------------------------------------

@override_settings(STATICFILES_STORAGE=PLAIN_STORAGE)
class DashboardOccupancyTest(TestCase):
    def setUp(self):
        self.url = reverse("dashboard")
        self.rt = make_room_type()

    def _occupancy(self):
        return self.client.get(self.url).context["dashboard"]["occupancy"]

    def test_occupancy_is_zero_when_no_rooms_exist(self):
        """Returns 0.0 when there are no rooms (avoids division by zero)."""
        self.assertEqual(self._occupancy(), 0.0)

    def test_occupancy_is_zero_when_no_confirmed_bookings(self):
        """Returns 0.0 when rooms exist but none have confirmed bookings."""
        make_room(self.rt, name="Room 1.1")
        self.assertEqual(self._occupancy(), 0.0)

    def test_occupancy_partial_percentage(self):
        """1 confirmed booking out of 2 rooms yields 50.0%."""
        room1 = make_room(self.rt, name="Room 1.1")
        make_room(self.rt, name="Room 1.2")
        make_booking(room1)
        self.assertEqual(self._occupancy(), 50.0)

    def test_occupancy_is_100_when_all_rooms_booked(self):
        """All rooms with confirmed bookings yields 100.0%."""
        room1 = make_room(self.rt, name="Room 1.1")
        make_booking(room1)
        self.assertEqual(self._occupancy(), 100.0)

    def test_cancelled_bookings_not_counted(self):
        """Cancelled (DEL) bookings must not be included in the occupancy count."""
        room1 = make_room(self.rt, name="Room 1.1")
        make_booking(room1, state=Booking.DELETED)
        self.assertEqual(self._occupancy(), 0.0)
