import uuid
from datetime import date

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Booking, Customer, Room, Room_type

PLAIN_STORAGE = "django.contrib.staticfiles.storage.StaticFilesStorage"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_room_type(name="Individual", price=20.0, max_guests=1):
    return Room_type.objects.create(name=name, price=price, max_guests=max_guests)


def make_room(room_type=None, name="Room 1.1"):
    if room_type is None:
        room_type = make_room_type()
    return Room.objects.create(room_type=room_type, name=name, description="")


def make_customer(name="Test Customer", email="test@test.com", phone="600000000"):
    return Customer.objects.create(name=name, email=email, phone=phone)


def make_booking(room, customer=None, checkin=None, checkout=None, state=Booking.NEW):
    if customer is None:
        customer = make_customer()
    if checkin is None:
        checkin = date(2025, 1, 10)
    if checkout is None:
        checkout = date(2025, 1, 15)
    days = (checkout - checkin).days
    return Booking.objects.create(
        room=room,
        customer=customer,
        checkin=checkin,
        checkout=checkout,
        guests=1,
        total=days * room.room_type.price,
        code=uuid.uuid4().hex[:8].upper(),
        state=state,
    )


# ---------------------------------------------------------------------------
# Tests: Edit booking dates
# ---------------------------------------------------------------------------

@override_settings(STATICFILES_STORAGE=PLAIN_STORAGE)
class EditBookingDatesTest(TestCase):
    def setUp(self):
        self.room_type = make_room_type(price=20.0)
        self.room = make_room(room_type=self.room_type)
        self.booking = make_booking(
            room=self.room,
            checkin=date(2025, 1, 10),
            checkout=date(2025, 1, 15),
        )
        self.url = reverse("edit_booking_dates", kwargs={"pk": self.booking.pk})

    def test_get_renders_form_with_current_dates(self):
        """GET pre-populates the form with the booking's current checkin and checkout."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "2025-01-10")
        self.assertContains(response, "2025-01-15")

    def test_valid_dates_save_booking(self):
        """Submitting valid new dates saves the booking and redirects to home."""
        response = self.client.post(self.url, {
            "checkin": "2025-02-01",
            "checkout": "2025-02-05",
        })
        self.assertRedirects(response, "/")
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2025, 2, 1))
        self.assertEqual(self.booking.checkout, date(2025, 2, 5))

    def test_total_recalculated_after_edit(self):
        """Total is recalculated as (new_days × room_type.price) after saving new dates."""
        self.client.post(self.url, {
            "checkin": "2025-03-01",
            "checkout": "2025-03-11",  # 10 days
        })
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.total, 10 * self.room_type.price)

    def test_conflict_shows_error_message(self):
        """If another confirmed booking overlaps the new dates, an error is shown."""
        make_booking(
            room=self.room,
            checkin=date(2025, 4, 5),
            checkout=date(2025, 4, 10),
            state=Booking.NEW,
        )
        response = self.client.post(self.url, {
            "checkin": "2025-04-03",
            "checkout": "2025-04-08",  # overlaps with the booking above
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas")

    def test_self_overlap_is_not_a_conflict(self):
        """Submitting the booking's own current dates is not treated as a conflict."""
        response = self.client.post(self.url, {
            "checkin": "2025-01-10",
            "checkout": "2025-01-15",
        })
        self.assertRedirects(response, "/")

    def test_cancelled_booking_not_counted_as_conflict(self):
        """A cancelled (DEL) booking on the same room and dates must not block the edit."""
        make_booking(
            room=self.room,
            checkin=date(2025, 5, 1),
            checkout=date(2025, 5, 7),
            state=Booking.DELETED,
        )
        response = self.client.post(self.url, {
            "checkin": "2025-05-01",
            "checkout": "2025-05-07",
        })
        self.assertRedirects(response, "/")

    def test_checkout_before_checkin_is_invalid(self):
        """checkout <= checkin must produce a field-level error."""
        response = self.client.post(self.url, {
            "checkin": "2025-06-10",
            "checkout": "2025-06-05",  # before checkin
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "La fecha de salida debe ser posterior a la de entrada")

    def test_edit_link_not_shown_for_cancelled_booking(self):
        """The 'Editar fechas' link must not appear in home for a cancelled booking."""
        self.booking.state = Booking.DELETED
        self.booking.save()
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, reverse("edit_booking_dates", kwargs={"pk": self.booking.pk}))

    def test_nonexistent_booking_returns_404(self):
        """GET and POST for a non-existent pk must return 404."""
        url = reverse("edit_booking_dates", kwargs={"pk": 99999})
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.post(url, {"checkin": "2025-07-01", "checkout": "2025-07-05"}).status_code,
            404,
        )

    def test_conflict_on_different_room_is_not_blocked(self):
        """A fully overlapping booking on a different room must not block the edit."""
        other_room = make_room(room_type=self.room_type, name="Room 1.2")
        make_booking(room=other_room, checkin=date(2025, 7, 1), checkout=date(2025, 7, 10))
        response = self.client.post(self.url, {
            "checkin": "2025-07-01",
            "checkout": "2025-07-10",
        })
        self.assertRedirects(response, "/")

    def test_same_day_checkin_and_checkout_is_invalid(self):
        """checkout == checkin (0-day stay) must be rejected."""
        response = self.client.post(self.url, {
            "checkin": "2025-08-01",
            "checkout": "2025-08-01",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "La fecha de salida debe ser posterior a la de entrada")

    def test_editing_cancelled_booking_redirects_without_changes(self):
        """POST to edit dates of a cancelled booking redirects home leaving dates unchanged."""
        self.booking.state = Booking.DELETED
        self.booking.save()
        self.client.post(self.url, {"checkin": "2025-09-01", "checkout": "2025-09-05"})
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2025, 1, 10))
        self.assertEqual(self.booking.checkout, date(2025, 1, 15))

    def test_edit_link_shown_for_confirmed_booking(self):
        """The 'Editar fechas' link must appear in home for a confirmed (NEW) booking."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("edit_booking_dates", kwargs={"pk": self.booking.pk}))

    def test_conflict_does_not_modify_booking(self):
        """When a conflict is detected the booking dates must remain unchanged in the DB."""
        make_booking(
            room=self.room,
            checkin=date(2025, 11, 5),
            checkout=date(2025, 11, 10),
            state=Booking.NEW,
        )
        self.client.post(self.url, {
            "checkin": "2025-11-03",
            "checkout": "2025-11-08",
        })
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2025, 1, 10))
        self.assertEqual(self.booking.checkout, date(2025, 1, 15))

    def test_adjacent_booking_counts_as_conflict(self):
        """A booking whose checkout equals the new checkin is treated as a conflict,
        consistent with the availability logic used in RoomSearchView."""
        make_booking(
            room=self.room,
            checkin=date(2025, 12, 1),
            checkout=date(2025, 12, 10),  # checkout == our new checkin
            state=Booking.NEW,
        )
        response = self.client.post(self.url, {
            "checkin": "2025-12-10",
            "checkout": "2025-12-15",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas")

