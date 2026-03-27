from django.test import TestCase
from datetime import date, timedelta
from ..models import Room, Room_type, Booking, Customer
from ..services.booking_service import is_room_available


class RoomAvailabilityServiceTest(TestCase):
    def setUp(self):
        room_type = Room_type.objects.create(name="Suite", price=100, max_guests=2)
        self.customer = Customer.objects.create(name="Test", email="t@t.com", phone="123")
        self.room = Room.objects.create(name="R1", description="", room_type=room_type)
        self.today = date.today()

    def test_room_available_when_no_bookings(self):
        result = is_room_available(
            self.room,
            self.today,
            self.today + timedelta(days=2)
        )
        self.assertTrue(result)

    def test_room_unavailable_with_conflict(self):
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            state=Booking.NEW,
            checkin=self.today,
            checkout=self.today + timedelta(days=3),
            guests=1,
            total=100,
            code="EXISTING"
        )
        result = is_room_available(
            self.room,
            self.today + timedelta(days=1),
            self.today + timedelta(days=2)
        )
        self.assertFalse(result)

    def test_exclude_booking_id_on_edit(self):
        booking = Booking.objects.create(
            room=self.room,
            customer=self.customer,
            state=Booking.NEW,
            checkin=self.today,
            checkout=self.today + timedelta(days=3),
            guests=1,
            total=100,
            code="TEST"
        )
        result = is_room_available(
            self.room,
            self.today,
            self.today + timedelta(days=3),
            exclude_booking_id=booking.id
        )
        self.assertTrue(result)

    def test_cancelled_bookings_ignored(self):
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            state=Booking.DELETED,
            checkin=self.today,
            checkout=self.today + timedelta(days=3),
            guests=1,
            total=100,
            code="CANCELLED"
        )
        result = is_room_available(
            self.room,
            self.today,
            self.today + timedelta(days=2)
        )
        self.assertTrue(result)

