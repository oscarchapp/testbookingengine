from django.test import TestCase, Client, override_settings
from django.urls import reverse
from datetime import date
from .models import Booking, Room, Room_type, Customer

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class BookingEditionTests(TestCase):
    def setUp(self):
        # Configuración inicial de datos para las pruebas
        self.client = Client()
        self.room_type = Room_type.objects.create(name="Doble", price=100.0, max_guests=2)
        self.room = Room.objects.create(name="Habitación 101", room_type=self.room_type)
        self.customer = Customer.objects.create(name="Alejandro Arboleda", email="alejandro.arboleda@test.com", phone="123456789")
        
        # Crear una reserva inicial (Reserva A)
        self.booking_a = Booking.objects.create(
            checkin=date(2026, 1, 1),
            checkout=date(2026, 1, 5), # 4 noches
            room=self.room,
            customer=self.customer,
            guests=2,
            total=400.0,
            state=Booking.NEW,
            code="AAAA1111"
        )

    def test_overlap_conflict(self):
        """Prueba que NO se puede mover una reserva a fechas ocupadas por otra"""
        # Crear otra reserva (Reserva B) que bloquea del 10 al 15 de Enero
        booking_b = Booking.objects.create(
            checkin=date(2026, 1, 10),
            checkout=date(2026, 1, 15),
            room=self.room,
            customer=self.customer,
            guests=2,
            total=500.0,
            state=Booking.NEW,
            code="BBBB2222"
        )
        
        # Intentar mover Reserva A para que se solape con Reserva B (ej. 12-14 Enero)
        response = self.client.post(reverse('edit_booking_dates', args=[self.booking_a.id]), {
            'checkin': '2026-01-12',
            'checkout': '2026-01-14'
        })
        
        # Debe retornar 200 OK (porque renderiza el template con el error)
        self.assertEqual(response.status_code, 200)
        # Verificar que contiene el mensaje de error actualizado
        self.assertContains(response, "no está disponible")
        self.assertContains(response, "Coincide con otra(s) reserva(s)")
        
        # Verificar que la base de datos NO se actualizó
        self.booking_a.refresh_from_db()
        self.assertEqual(self.booking_a.checkin, date(2026, 1, 1))

    def test_exclude_self(self):
        """Prueba que una reserva no choca consigo misma al editarse (auto-exclusión)"""
        # Mover Reserva A de (1-5 Enero) a (2-6 Enero). 
        # La lógica debe saber que el rango ocupado (1-5) es de ELLA MISMA y excluirlo.
        
        response = self.client.post(reverse('edit_booking_dates', args=[self.booking_a.id]), {
            'checkin': '2026-01-02',
            'checkout': '2026-01-06'
        })
        
        # Debe redirigir al home (éxito)
        self.assertRedirects(response, "/")
        
        # Verificar que la base de datos SÍ se actualizó
        self.booking_a.refresh_from_db()
        self.assertEqual(self.booking_a.checkin, date(2026, 1, 2))
        self.assertEqual(self.booking_a.checkout, date(2026, 1, 6))

    def test_price_update(self):
        """Prueba que el precio total se recalcula al cambiar la duración"""
        # Cambiar duración de 4 noches a 2 noches
        # Precio es 100/noche -> Total debe bajar a 200
        
        response = self.client.post(reverse('edit_booking_dates', args=[self.booking_a.id]), {
            'checkin': '2026-01-01',
            'checkout': '2026-01-03'
        })
        
        self.assertRedirects(response, "/")
        self.booking_a.refresh_from_db()
        self.assertEqual(self.booking_a.total, 200.0)

    def test_invalid_dates(self):
        """Prueba que falla si la fecha de salida es anterior a la de entrada"""
        response = self.client.post(reverse('edit_booking_dates', args=[self.booking_a.id]), {
            'checkin': '2026-01-05',
            'checkout': '2026-01-01'
        })
        
        self.assertContains(response, "La fecha de salida debe ser posterior")
