from django.test import TestCase
from django.urls import reverse
from datetime import date, timedelta
from .models import Room, Room_type, Booking, Customer
from .forms import EditBookingDatesForm


class EditBookingDatesTests(TestCase):
    """Comprehensive tests for booking dates edit functionality"""
    
    @classmethod
    def setUpTestData(cls):
        """Set up test data once for all tests"""
        cls.room_type = Room_type.objects.create(name='Doble', price=30.0, max_guests=2)
        cls.room_1 = Room.objects.create(name='Room 1.1', description='Test room', room_type=cls.room_type)
        cls.customer = Customer.objects.create(name='Test User', email='test@emailtest.com', phone='123456789')
    
    def setUp(self):
        """Create a booking for each test"""
        self.today = date.today()
        self.booking = Booking.objects.create(
            code='TEST0001',
            checkin=self.today + timedelta(days=5),
            checkout=self.today + timedelta(days=10),
            room=self.room_1,
            guests=2,
            customer=self.customer,
            total=150.0,
            state='NEW'
        )
    
    # Form tests
    def test_form_has_correct_fields_and_labels(self):
        """Test form structure and labels"""
        form = EditBookingDatesForm()
        self.assertEqual(list(form.fields.keys()), ['checkin', 'checkout'])
        self.assertEqual(form.fields['checkin'].label, 'Fecha de entrada')
        self.assertEqual(form.fields['checkout'].label, 'Fecha de salida')
    
    # View GET tests
    def test_get_request_renders_form(self):
        """Test GET request renders form with booking data"""
        response = self.client.get(reverse('edit_booking_dates', kwargs={'pk': self.booking.id}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'edit_booking_dates.html')
        self.assertIsInstance(response.context['form'], EditBookingDatesForm)
    
    # Successful edit tests
    def test_successful_edit_updates_dates_and_recalculates_price(self):
        """Test successful date change updates booking and recalculates total"""
        new_checkin = self.today + timedelta(days=20)
        new_checkout = self.today + timedelta(days=27)
        
        response = self.client.post(reverse('edit_booking_dates', kwargs={'pk': self.booking.id}), {
            'checkin': new_checkin.strftime('%Y-%m-%d'),
            'checkout': new_checkout.strftime('%Y-%m-%d')
        })
        
        self.assertRedirects(response, '/')
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, new_checkin)
        self.assertEqual(self.booking.checkout, new_checkout)
        self.assertEqual(self.booking.total, 210.0)  # 7 days * 30€
    
    # Conflict detection tests
    def test_edit_fails_when_room_occupied_in_new_dates(self):
        """Test validation prevents overbooking"""
        Booking.objects.create(
            code='CONFLICT',
            checkin=self.today + timedelta(days=20),
            checkout=self.today + timedelta(days=25),
            room=self.room_1,
            guests=2,
            customer=self.customer,
            total=150.0,
            state='NEW'
        )
        
        response = self.client.post(reverse('edit_booking_dates', kwargs={'pk': self.booking.id}), {
            'checkin': (self.today + timedelta(days=22)).strftime('%Y-%m-%d'),
            'checkout': (self.today + timedelta(days=27)).strftime('%Y-%m-%d')
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', None, 'No hay disponibilidad para las fechas seleccionadas')
    
    def test_edit_succeeds_when_conflict_is_canceled_booking(self):
        """Test canceled bookings don't block availability"""
        Booking.objects.create(
            code='CANCELED',
            checkin=self.today + timedelta(days=20),
            checkout=self.today + timedelta(days=25),
            room=self.room_1,
            guests=2,
            customer=self.customer,
            total=150.0,
            state='DEL'
        )
        
        response = self.client.post(reverse('edit_booking_dates', kwargs={'pk': self.booking.id}), {
            'checkin': (self.today + timedelta(days=22)).strftime('%Y-%m-%d'),
            'checkout': (self.today + timedelta(days=24)).strftime('%Y-%m-%d')
        })
        
        self.assertRedirects(response, '/')
    
    def test_booking_does_not_conflict_with_itself(self):
        """Test booking can keep same dates without self-conflict"""
        response = self.client.post(reverse('edit_booking_dates', kwargs={'pk': self.booking.id}), {
            'checkin': self.booking.checkin.strftime('%Y-%m-%d'),
            'checkout': self.booking.checkout.strftime('%Y-%m-%d')
        })
        self.assertRedirects(response, '/')
    
    # Date validation tests
    def test_validation_prevents_checkout_before_or_equal_checkin(self):
        """Test checkout must be after checkin"""
        response = self.client.post(reverse('edit_booking_dates', kwargs={'pk': self.booking.id}), {
            'checkin': (self.today + timedelta(days=20)).strftime('%Y-%m-%d'),
            'checkout': (self.today + timedelta(days=20)).strftime('%Y-%m-%d')
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'checkout', 'La fecha de salida debe ser posterior a la fecha de entrada')