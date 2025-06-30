from django.test import TestCase
from django.urls import reverse

from .models import Room, Room_type, Booking, Customer

from datetime import date, timedelta


class DashboardViewTest(TestCase):

    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="Individual", price=10.0, max_guests=10
        )

        self.customer = Customer.objects.create(
            name="John Doe", email="john@example.com", phone="123456789"
        )

        self.rooms = Room.objects.bulk_create(
            [
                Room(name="Room 1.1", room_type=self.room_type),
                Room(name="Room 1.2", room_type=self.room_type),
                Room(name="Room 2.1", room_type=self.room_type),
                Room(name="Room 2.2", room_type=self.room_type),
            ]
        )

        self.today = date.today()
        self.tomorrow = self.today + timedelta(days=1)

    def test_dashboard_view_status_code(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)

    def test_new_bookings_count(self):
        Booking.objects.bulk_create(
            [
                Booking(
                    room=self.rooms[0],
                    checkin=self.today,
                    checkout=self.tomorrow,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
                Booking(
                    room=self.rooms[1],
                    checkin=self.today,
                    checkout=self.tomorrow,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
            ]
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["dashboard"]["new_bookings"], 2)

    def test_incoming_guests_count(self):
        Booking.objects.bulk_create(
            [
                Booking(
                    room=self.rooms[0],
                    checkin=self.today,
                    checkout=self.tomorrow,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
                Booking(
                    room=self.rooms[1],
                    checkin=self.today,
                    checkout=self.tomorrow,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
            ]
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["dashboard"]["incoming_guests"], 2)

    def test_outcoming_guests_count(self):
        Booking.objects.bulk_create(
            [
                Booking(
                    room=self.rooms[0],
                    checkin=self.today,
                    checkout=self.today,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
                Booking(
                    room=self.rooms[1],
                    checkin=self.today,
                    checkout=self.tomorrow,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
            ]
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["dashboard"]["outcoming_guests"], 1)

    def test_invoiced_value(self):
        Booking.objects.bulk_create(
            [
                Booking(
                    room=self.rooms[0],
                    checkin=self.today,
                    checkout=self.today,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
                Booking(
                    room=self.rooms[1],
                    checkin=self.today,
                    checkout=self.tomorrow,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
            ]
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["dashboard"]["invoiced"]["total__sum"], 40.0)

    def test_occupation_average_value(self):
        Booking.objects.bulk_create(
            [
                Booking(
                    room=self.rooms[0],
                    checkin=self.today,
                    checkout=self.today,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
                Booking(
                    room=self.rooms[1],
                    checkin=self.today,
                    checkout=self.tomorrow,
                    total=20.0,
                    created=self.today,
                    customer=self.customer,
                    state="NEW",
                    guests=2,
                ),
            ]
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["dashboard"]["occupation_average"], 50.0)
