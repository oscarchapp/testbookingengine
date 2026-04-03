import datetime

from django.test import TestCase, Client, override_settings
from django.urls import reverse

from .models import Room, Room_type, Booking, Customer


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class RoomsViewFilterTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse("rooms")
        room_type = Room_type.objects.create(name="Standard", price=100.0, max_guests=2)
        Room.objects.create(name="Room 1.1", description="", room_type=room_type)
        Room.objects.create(name="Room 1.2", description="", room_type=room_type)
        Room.objects.create(name="Room 2.1", description="", room_type=room_type)

    def test_no_filter_returns_all_rooms(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 3)

    def test_filter_by_partial_name_matches_correctly(self):
        response = self.client.get(self.url, {"search": "Room 1"})
        self.assertEqual(response.status_code, 200)
        names = [r["name"] for r in response.context["rooms"]]
        self.assertIn("Room 1.1", names)
        self.assertIn("Room 1.2", names)
        self.assertNotIn("Room 2.1", names)

    def test_filter_is_case_insensitive(self):
        response = self.client.get(self.url, {"search": "room 1"})
        names = [r["name"] for r in response.context["rooms"]]
        self.assertIn("Room 1.1", names)
        self.assertIn("Room 1.2", names)
        self.assertNotIn("Room 2.1", names)

    def test_filter_no_results(self):
        response = self.client.get(self.url, {"search": "Suite"})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 0)

    def test_filter_exact_name(self):
        response = self.client.get(self.url, {"search": "Room 1.1"})
        names = [r["name"] for r in response.context["rooms"]]
        self.assertEqual(names, ["Room 1.1"])

    def test_search_value_passed_to_context(self):
        response = self.client.get(self.url, {"search": "Room 1"})
        self.assertEqual(response.context["search"], "Room 1")

    def test_empty_search_param_returns_all_rooms(self):
        response = self.client.get(self.url, {"search": ""})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 3)

    def test_form_renders_with_search_value(self):
        response = self.client.get(self.url, {"search": "Room 1"})
        self.assertContains(response, 'value="Room 1"')


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class DashboardOccupancyTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse("dashboard")
        self.room_type = Room_type.objects.create(name="Standard", price=100.0, max_guests=2)
        self.customer = Customer.objects.create(name="Test", email="t@t.com", phone="123")

    def _create_room(self, name):
        return Room.objects.create(name=name, description="", room_type=self.room_type)

    def _create_booking(self, room, state="NEW"):
        return Booking.objects.create(
            room=room,
            customer=self.customer,
            checkin=datetime.date(2026, 4, 1),
            checkout=datetime.date(2026, 4, 3),
            guests=1,
            total=200.0,
            code="ABC12345",
            state=state,
        )

    def _get_occupancy(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        return response.context["dashboard"]["occupancy_pct"]

    def test_no_rooms_occupancy_is_zero(self):
        self.assertEqual(self._get_occupancy(), 0)

    def test_rooms_no_bookings_occupancy_is_zero(self):
        self._create_room("Room 1")
        self._create_room("Room 2")
        self.assertEqual(self._get_occupancy(), 0)

    def test_partial_occupancy(self):
        room1 = self._create_room("Room 1")
        self._create_room("Room 2")
        self._create_booking(room1, state="NEW")
        self.assertAlmostEqual(self._get_occupancy(), 50.0)

    def test_full_occupancy(self):
        room1 = self._create_room("Room 1")
        room2 = self._create_room("Room 2")
        self._create_booking(room1, state="NEW")
        self._create_booking(room2, state="NEW")
        self.assertAlmostEqual(self._get_occupancy(), 100.0)

    def test_deleted_bookings_not_counted(self):
        room1 = self._create_room("Room 1")
        self._create_room("Room 2")
        self._create_booking(room1, state="DEL")
        self.assertEqual(self._get_occupancy(), 0)

    def test_mixed_states_only_new_counted(self):
        room1 = self._create_room("Room 1")
        room2 = self._create_room("Room 2")
        self._create_booking(room1, state="NEW")
        self._create_booking(room2, state="DEL")
        self.assertAlmostEqual(self._get_occupancy(), 50.0)

    def test_occupancy_rendered_in_template(self):
        room1 = self._create_room("Room 1")
        self._create_booking(room1, state="NEW")
        response = self.client.get(self.url)
        self.assertContains(response, "% ocupación")
        self.assertContains(response, "100.00%")


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class EditBookingDatesViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        room_type = Room_type.objects.create(name="Standard", price=100.0, max_guests=2)
        self.room = Room.objects.create(name="Room 1", description="", room_type=room_type)
        self.other_room = Room.objects.create(name="Room 2", description="", room_type=room_type)
        customer = Customer.objects.create(name="Test", email="t@t.com", phone="123")
        self.booking = Booking.objects.create(
            room=self.room,
            customer=customer,
            checkin=datetime.date(2026, 5, 1),
            checkout=datetime.date(2026, 5, 5),
            guests=1,
            total=400.0,
            code="ORIG0001",
            state="NEW",
        )
        self.url = reverse("edit_booking_dates", args=[self.booking.pk])

    def test_get_renders_form_with_current_dates(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Editar fechas de reserva")
        self.assertEqual(response.context["form"].instance, self.booking)

    def test_post_valid_dates_updates_booking_and_redirects(self):
        response = self.client.post(self.url, {
            "checkin": "2026-06-01",
            "checkout": "2026-06-05",
        })
        self.assertRedirects(response, reverse("home"))
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, datetime.date(2026, 6, 1))
        self.assertEqual(self.booking.checkout, datetime.date(2026, 6, 5))

    def test_post_overlap_with_other_booking_shows_error(self):
        customer2 = Customer.objects.create(name="Other", email="o@o.com", phone="456")
        Booking.objects.create(
            room=self.room,
            customer=customer2,
            checkin=datetime.date(2026, 5, 10),
            checkout=datetime.date(2026, 5, 20),
            guests=1,
            total=1000.0,
            code="OTHER001",
            state="NEW",
        )
        response = self.client.post(self.url, {
            "checkin": "2026-05-08",
            "checkout": "2026-05-15",
        })
        self.assertEqual(response.status_code, 200)
        messages_list = list(response.context["messages"])
        self.assertTrue(any("No hay disponibilidad" in str(m) for m in messages_list))

    def test_post_overlap_with_itself_is_allowed(self):
        response = self.client.post(self.url, {
            "checkin": "2026-05-01",
            "checkout": "2026-05-05",
        })
        self.assertRedirects(response, reverse("home"))

    def test_post_overlap_on_different_room_is_allowed(self):
        customer2 = Customer.objects.create(name="Other", email="o@o.com", phone="456")
        Booking.objects.create(
            room=self.other_room,
            customer=customer2,
            checkin=datetime.date(2026, 6, 1),
            checkout=datetime.date(2026, 6, 10),
            guests=1,
            total=900.0,
            code="OTHER002",
            state="NEW",
        )
        response = self.client.post(self.url, {
            "checkin": "2026-06-01",
            "checkout": "2026-06-10",
        })
        self.assertRedirects(response, reverse("home"))

    def test_post_deleted_booking_does_not_block(self):
        customer2 = Customer.objects.create(name="Other", email="o@o.com", phone="456")
        Booking.objects.create(
            room=self.room,
            customer=customer2,
            checkin=datetime.date(2026, 6, 1),
            checkout=datetime.date(2026, 6, 10),
            guests=1,
            total=900.0,
            code="OTHER003",
            state="DEL",
        )
        response = self.client.post(self.url, {
            "checkin": "2026-06-01",
            "checkout": "2026-06-10",
        })
        self.assertRedirects(response, reverse("home"))

    def test_post_invalid_form_rerenders(self):
        response = self.client.post(self.url, {
            "checkin": "",
            "checkout": "",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Editar fechas de reserva")
        self.assertTrue(response.context["form"].errors)
