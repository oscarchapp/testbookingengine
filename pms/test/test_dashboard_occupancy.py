# pms/test/test_dashboard_occupancy.py
from django.test import TestCase, Client
from django.urls import reverse
from pms.models import Room, Booking
from datetime import date, timedelta

class DashboardViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse('dashboard')
        self.today = date.today()
        self.tomorrow = self.today + timedelta(days=1)

        # Create rooms
        self.room1 = Room.objects.create(name="101")
        self.room2 = Room.objects.create(name="102")

    def test_dashboard_no_bookings(self):
        """
        Case 1: There are no reservations.
        The system should display 0% occupancy.
        """
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        context = response.context['dashboard']
        self.assertEqual(context['occupancy_percentage'], 0)

    def test_dashboard_with_bookings(self):
        """
        Case 2: One of the two rooms is booked.
        The system should calculate 50% occupancy.
        """
        Booking.objects.create(
            room=self.room1,
            state="NEW",
            checkin=self.today,
            checkout=self.tomorrow,
            guests=2,      
            total=150.0    
        )

        response = self.client.get(self.url)
        context = response.context['dashboard']

        self.assertEqual(context['total_rooms'], 2)
        self.assertEqual(context['confirmed_bookings'], 1)
        self.assertAlmostEqual(context['occupancy_percentage'], 50.0)

    def test_dashboard_full_occupancy(self):
        """
        Case 3: All rooms are occupied.
        The system should display 100% occupancy.
        """
        Booking.objects.create(
            room=self.room1,
            state="NEW",
            checkin=self.today,
            checkout=self.tomorrow,
            guests=1,
            total=200
        )
        Booking.objects.create(
            room=self.room2,
            state="NEW",
            checkin=self.today,
            checkout=self.tomorrow,
            guests=3,
            total=300
        )

        response = self.client.get(self.url)
        context = response.context['dashboard']

        self.assertEqual(context['confirmed_bookings'], 2)
        self.assertAlmostEqual(context['occupancy_percentage'], 100.0)
