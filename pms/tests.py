from django.test import TestCase
from .models import Room, Room_type, Booking, Customer

class RoomsViewTest(TestCase):
    
    def setUp(self):
        room_type = Room_type.objects.create(
            name="Simple",
            price=20,
            max_guests=1
        )
        Room.objects.create(name="Room 1.1", description="", room_type=room_type)
        Room.objects.create(name="Room 1.2", description="", room_type=room_type)
        Room.objects.create(name="Room 2.1", description="", room_type=room_type)
        
    def test_sin_filtro(self):
        response = self.client.get('/rooms/')
        self.assertEqual(len(response.context['rooms']), 3)

    def test_con_filtro(self):
        response = self.client.get('/rooms/?name_room=Room 1')
        self.assertEqual(len(response.context['rooms']), 2)

    def test_filtro_sin_resultados(self):
        response = self.client.get('/rooms/?name_room=Room 99')
        self.assertEqual(len(response.context['rooms']), 0)


class DashboardViewTest(TestCase):

    def setUp(self):
        from datetime import date
        room_type = Room_type.objects.create(name="Simple", price=20, max_guests=1)
        room = Room.objects.create(name="Room 1.1", description="", room_type=room_type)
        customer = Customer.objects.create(name="Test", email="test@test.com", phone="123")
        Booking.objects.create(
            checkin=date(2026, 5, 1),
            checkout=date(2026, 5, 3),
            room=room,
            customer=customer,
            guests=1,
            total=40,
            code="TEST0001",
            state="NEW"
        )
        
    def test_porcentaje_ocupacion(self):
        response = self.client.get('/dashboard/')
        self.assertEqual(response.context['dashboard']['porcentaje_ocupacion'], 100.0)
        
class EditBookingDatesViewTest(TestCase):

    def setUp(self):
        from datetime import date
        room_type = Room_type.objects.create(name="Simple", price=20, max_guests=1)
        self.room = Room.objects.create(name="Room 1.1", description="", room_type=room_type)
        customer = Customer.objects.create(name="Test", email="test@test.com", phone="123")
        self.booking = Booking.objects.create(
            checkin=date(2026, 5, 1),
            checkout=date(2026, 5, 3),
            room=self.room,
            customer=customer,
            guests=1,
            total=40,
            code="TEST0002",
            state="NEW"
        )

    def test_edicion_exitosa(self):
        response = self.client.post(f'/booking/{self.booking.id}/edit-dates', {
            'checkin': '2026-6-1',
            'checkout': '2026-6-3'
        })
        self.assertEqual(response.status_code, 302)

    def test_edicion_con_conflicto(self):
        from datetime import date
        customer2 = Customer.objects.create(name="Test2", email="test2@test.com", phone="456")
        Booking.objects.create(
            checkin=date(2026, 7, 1),
            checkout=date(2026, 7, 5),
            room=self.room,
            customer=customer2,
            guests=1,
            total=80,
            code="TEST0003",
            state="NEW"
        )
        response = self.client.post(f'/booking/{self.booking.id}/edit-dates', {
            'checkin': '2026-7-2',
            'checkout': '2026-7-4'
        })
        self.assertContains(response, 'No hay disponibilidad para las fechas seleccionadas')