from django.test import TestCase, Client,override_settings
from django.utils import timezone
from datetime import timedelta
from pms.models import Customer, Room_type, Room, Booking

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class DashboardViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = '/dashboard/'
        self.field = "occupation_percentage"
        # Dates 
        self.today = timezone.now().date()
        self.yesterday = self.today - timedelta(days=1)
        self.tomorrow = self.today + timedelta(days=1)

        # Create customer and room type
        self.customer = Customer.objects.create(name="Test User", email="test@test.com", phone="123456789")
        self.room_type = Room_type.objects.create(name="Doble", price=50.0, max_guests=2)

        # Create 2 rooms
        self.room1 = Room.objects.create(name="101", room_type=self.room_type, description="A")
        self.room2 = Room.objects.create(name="102", room_type=self.room_type, description="B")

        
        # Reservation A: incoming today, outcoming tomorrow 
        self.b1 = Booking.objects.create(
            checkin=self.today, checkout=self.tomorrow, room=self.room1,
            guests=1, customer=self.customer, total=100.0, code="B001", state=Booking.NEW
        )

        # Reservation B: incoming yesterday, outcoming today
        self.b2 = Booking.objects.create(
            checkin=self.yesterday, checkout=self.today, room=self.room2,
            guests=1, customer=self.customer, total=150.0, code="B002", state=Booking.NEW
        )

        # Reservation C: incoming today, but is cancelled
        self.b3 = Booking.objects.create(
            checkin=self.today, checkout=self.tomorrow, room=self.room1,
            guests=1, customer=self.customer, total=500.0, code="B003", state=Booking.DELETED
        )

    def test_dashboard_occupation_percentage_calculation(self):
        """
        Case: 2 rooms total, 1 active reservation crossing today, 1 checkout today, 1 cancelled.
        Expect: 50.0% occupation
        """
        response = self.client.get(self.url)
        dashboard = response.context['dashboard']

        self.assertEqual(dashboard[self.field], 50.0)


    def test_dashboard_zero_rooms_available(self):
        """
        Case: 0 rooms available in DB
        Expect: 0% occupation 
        """

        # Delete rooms
        Room.objects.all().delete()
        
        response = self.client.get(self.url)
        dashboard = response.context['dashboard']
        
        self.assertEqual(dashboard[self.field], 0)