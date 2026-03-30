from django.test import TestCase
from django.urls import reverse
from datetime import date
from .models import Room, Room_type, Booking, Customer

class DashboardViewTestCase(TestCase):
    def setUp(self):
        # Create Room Types
        self.single_type = Room_type.objects.create(name="Individual", price=20, max_guests=1)
        
        # Create Rooms
        self.room1 = Room.objects.create(name="101", room_type=self.single_type, description="Room 101")
        self.room2 = Room.objects.create(name="102", room_type=self.single_type, description="Room 102")
        self.room3 = Room.objects.create(name="103", room_type=self.single_type, description="Room 103")
        self.room4 = Room.objects.create(name="104", room_type=self.single_type, description="Room 104")

        # Create Customer
        self.customer = Customer.objects.create(name="Adan Perez", email="adan@perez.com", phone="123009988")

    def test_occupancy_percentage_with_no_bookings(self):
        # 0 bookings, 4 rooms === occupancy should be 0.0
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard']['occupancy_percentage'], 0.0)

    def test_occupancy_percentage_with_bookings(self):
        # Create *1 NEW* booking and *1 DEL* booking
        Booking.objects.create(
            state="NEW", checkin=date(2026, 4, 1), checkout=date(2026, 4, 5),
            room=self.room1, guests=1, customer=self.customer, total=80, code="B001"
        )
        Booking.objects.create(
            state="DEL", checkin=date(2026, 4, 1), checkout=date(2026, 4, 5),
            room=self.room2, guests=1, customer=self.customer, total=80, code="B002"
        )

        # *1 confirmed* booking out of 4 rooms = 25.0%
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard']['occupancy_percentage'], 25.0)

    def test_occupancy_percentage_zero_rooms(self):
        Room.objects.all().delete()
        # *0 confirmed* booking out of 0 rooms = 0.0% (to avoid divide by zero)
        response = self.client.get('/dashboard/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard']['occupancy_percentage'], 0.0)
