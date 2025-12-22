from django.test import TestCase, Client, override_settings
from django.urls import reverse
from datetime import date
from .models import Booking, Room, Room_type, Customer

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DashboardOccupancyTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.room_type = Room_type.objects.create(name="Standard", price=50.0, max_guests=2)
        # Crear 2 habitaciones
        self.room1 = Room.objects.create(name="101", room_type=self.room_type)
        self.room2 = Room.objects.create(name="102", room_type=self.room_type)
        self.customer = Customer.objects.create(name="Tester", email="test@test.com", phone="123")
        
        # Fecha de hoy para las pruebas
        self.today = date.today()

    def test_calculate_50_percent(self):
        """Prueba con 2 habitaciones y 1 ocupada (debe dar 50%)"""
        # Crear reserva activa HOY para la habitación 101
        Booking.objects.create(
            checkin=self.today,
            checkout=date.fromordinal(self.today.toordinal() + 1), # Mañana
            room=self.room1,
            customer=self.customer,
            guests=1,
            total=50.0,
            state=Booking.NEW,
            code="RES01"
        )
        
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard']['occupancy_rate'], 50.0)

    def test_calculate_0_percent(self):
        """Prueba con hotel vacío (debe dar 0%)"""
        # No creamos ninguna reserva activa
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard']['occupancy_rate'], 0.0)

    def test_calculate_100_percent(self):
        """Prueba con hotel lleno (debe dar 100%)"""
        # Crear reserva para hab 101
        Booking.objects.create(
            checkin=self.today,
            checkout=date.fromordinal(self.today.toordinal() + 1),
            room=self.room1,
            customer=self.customer,
            guests=1, total=50, state=Booking.NEW, code="RES01"
        )
        # Crear reserva para hab 102
        Booking.objects.create(
            checkin=self.today,
            checkout=date.fromordinal(self.today.toordinal() + 1),
            room=self.room2,
            customer=self.customer,
            guests=1, total=50, state=Booking.NEW, code="RES02"
        )
        
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard']['occupancy_rate'], 100.0)
