from django.test import TestCase, override_settings
from .models import Room, Room_type, Booking,Customer
from django.utils import timezone
from django.urls import reverse
# Create your tests here.

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DashboardOccupancyPercentageTest(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(name='Doble', price=30, max_guests=2)
        self.customer = Customer.objects.create(name="TestPerson", email="person@test.com", phone="123123123")
        for i in range(4):
            Room.objects.create(name=f"Room {i}", room_type=self.room_type)

        Booking.objects.create(
            checkin=timezone.now().date(),
            checkout=timezone.now().date(),
            room=Room.objects.first(),
            state="NEW",
            guests=1,
            customer=self.customer,
            total=30,
            code="R01"
        )
        Booking.objects.create(
            checkin=timezone.now().date(),
            checkout=timezone.now().date(),
            room=Room.objects.last(),
            state="NEW",
            guests=2,
            customer=self.customer,
            total=30,
            code="R02"
        )
        Booking.objects.create(
            checkin=timezone.now().date(),
            checkout=timezone.now().date(),
            room=None,
            state="DEL",
            guests=1,
            customer=self.customer,
            total=0.0,
            code="R03"
        )

    """Verifica que el calculo de porcentaje de ocupacion sea el correcto."""
    def test_occupancy_precentage(self):
        response = self.client.get(reverse('dashboard'))
        occupancy = response.context['dashboard']['occupancy_perc']
        self.assertEqual(occupancy, 50.00)
        self.assertContains(response, "50.00%")

    """Verifica que no da error al dividir por 0 en caso de no existir habitaciones."""
    def test_divide_by_zero(self):
        Room.objects.all().delete()
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['dashboard']['occupancy_perc'], 0)