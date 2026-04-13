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