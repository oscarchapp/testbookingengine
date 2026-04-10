from django.test import TestCase, override_settings
from django.urls import reverse

from pms.models import Room, Room_type, Customer, Booking


# Create your tests here.
@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class DashboardViewTest(TestCase):
    def setUp(self):
        room_type = Room_type.objects.create(
            name="Single",
            max_guests=1,
            price=20
        )

        room_1 = Room.objects.create(name="Room 1.1", room_type=room_type)
        Room.objects.create(name="Room 1.2", room_type=room_type)

        customer = Customer.objects.create(
            name="John Doe",
            email="john@example.com",
            phone="123456789"
        )

        Booking.objects.create(
            room=room_1,
            customer=customer,
            checkin="2022-01-01",
            checkout="2022-01-02",
            guests=1,
            total=20,
            code="ABC123",
            state="NEW"
        )

    def test_dashboard_shows_occupation_percentage(self):
        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "% ocupación")
        self.assertContains(response, "50.00%")

    def test_dashboard_shows_zero_occupation_when_no_rooms_exist(self):
      response = self.client.get(reverse("dashboard"))

      self.assertEqual(response.status_code, 200)
      self.assertContains(response, "% ocupación")
      self.assertContains(response, "0.00%")