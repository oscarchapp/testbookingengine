from datetime import date, timedelta
from django.test import TestCase, Client
from django.urls import reverse
from pms.models import Room, Room_type, Customer, Booking


class EditBookingDatesViewTest(TestCase):
    def setUp(self):
        """Set up test data"""
        self.client = Client()
        
        # Create room type
        self.room_type = Room_type.objects.create(
            name="Standard",
            price=100.0,
            max_guests=2
        )
        
        # Create room
        self.room = Room.objects.create(
            room_type=self.room_type,
            name="Room 101",
            description="A standard room"
        )
        
        # Create customer
        self.customer = Customer.objects.create(
            name="John Doe",
            email="john@example.com",
            phone="123456789"
        )
        
        # Create booking
        today = date.today()
        self.booking = Booking.objects.create(
            checkin=today + timedelta(days=1),
            checkout=today + timedelta(days=3),
            room=self.room,
            guests=2,
            customer=self.customer,
            total=200.0,
            code="TEST001",
            state="NEW"
        )
    
    def test_edit_dates_view_get(self):
        """Test GET request to edit booking dates"""
        response = self.client.get(reverse('edit_booking_dates', kwargs={'pk': self.booking.id}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Editar fechas de la reserva")
        self.assertContains(response, self.booking.code)
    
    def test_edit_dates_success(self):
        """Test successful date update with no conflicts"""
        today = date.today()
        new_checkin = today + timedelta(days=10)
        new_checkout = today + timedelta(days=12)
        
        response = self.client.post(
            reverse('edit_booking_dates', kwargs={'pk': self.booking.id}),
            {
                'checkin': new_checkin.strftime('%Y-%m-%d'),
                'checkout': new_checkout.strftime('%Y-%m-%d')
            }
        )
        
        # Should redirect to home
        self.assertEqual(response.status_code, 302)
        
        # Verify booking was updated
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, new_checkin)
        self.assertEqual(self.booking.checkout, new_checkout)
        # 2 days * 100 = 200
        self.assertEqual(self.booking.total, 200.0)
    
    def test_edit_dates_conflict(self):
        """Test date update with conflicting booking"""
        today = date.today()
        
        # Create a conflicting booking
        conflicting_booking = Booking.objects.create(
            checkin=today + timedelta(days=5),
            checkout=today + timedelta(days=7),
            room=self.room,
            guests=2,
            customer=self.customer,
            total=200.0,
            code="TEST002",
            state="NEW"
        )
        
        # Try to update original booking to overlap with conflicting booking
        new_checkin = today + timedelta(days=6)
        new_checkout = today + timedelta(days=8)
        
        response = self.client.post(
            reverse('edit_booking_dates', kwargs={'pk': self.booking.id}),
            {
                'checkin': new_checkin.strftime('%Y-%m-%d'),
                'checkout': new_checkout.strftime('%Y-%m-%d')
            }
        )
        
        # Should not redirect (stay on same page with error)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas")
        
        # Verify booking was NOT updated
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, today + timedelta(days=1))
        self.assertEqual(self.booking.checkout, today + timedelta(days=3))
    
    def test_edit_dates_ignores_deleted_bookings(self):
        """Test that deleted bookings don't affect availability"""
        today = date.today()
        
        # Create a deleted booking
        deleted_booking = Booking.objects.create(
            checkin=today + timedelta(days=5),
            checkout=today + timedelta(days=7),
            room=self.room,
            guests=2,
            customer=self.customer,
            total=200.0,
            code="TEST003",
            state="DEL"  # Deleted booking
        )
        
        # Try to update to overlap with deleted booking (should succeed)
        new_checkin = today + timedelta(days=6)
        new_checkout = today + timedelta(days=8)
        
        response = self.client.post(
            reverse('edit_booking_dates', kwargs={'pk': self.booking.id}),
            {
                'checkin': new_checkin.strftime('%Y-%m-%d'),
                'checkout': new_checkout.strftime('%Y-%m-%d')
            }
        )
        
        # Should redirect (success)
        self.assertEqual(response.status_code, 302)
        
        # Verify booking WAS updated
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, new_checkin)
        self.assertEqual(self.booking.checkout, new_checkout)
