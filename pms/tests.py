from django.test import TestCase, RequestFactory, Client
from django.contrib.auth.models import User
from .forms import RoomSearchForm, BookingDatesForm
from .models import Room, Room_type, Booking, Customer
from datetime import date, timedelta
from django.urls import reverse
from django.test import override_settings


## Formulario de búsqueda en la vista de habitaciones
class RoomSearchFormTest(TestCase):
    """Tests para verificar que el formulario RoomSearchForm se renderiza correctamente"""
    def test_room_search_form_has_name_field(self):
        """Verificar que el formulario contiene el campo 'name'"""
        form = RoomSearchForm()
        self.assertIn('name', form.fields)
        self.assertEqual(form.fields['name'].label, 'Buscar habitación')
        
    def test_room_search_form_renders_name_field(self):
        """Verificar que el campo 'name' se renderiza correctamente en HTML"""
        form = RoomSearchForm()
        html = str(form['name'])
        self.assertIn('type=', html)
        self.assertIn('name="name"', html)


# Tests para verificar la lógica de búsqueda de habitaciones en la vista RoomsView
class RoomsViewSearchLogicTest(TestCase):
    """Tests para verificar la lógica de búsqueda de habitaciones"""
    def setUp(self):
        """Crear datos de prueba"""
        # Crear tipos de habitación
        self.room_type_1 = Room_type.objects.create(name='Estándar', price=100, max_guests=2)
        self.room_type_2 = Room_type.objects.create(name='Suite', price=200, max_guests=4)
        
        # Crear habitaciones
        self.room_1 = Room.objects.create(name='Room 1.1', room_type=self.room_type_1, description='Habitación estándar 1')
        self.room_2 = Room.objects.create(name='Room 1.2', room_type=self.room_type_1, description='Habitación estándar 2')
        self.room_3 = Room.objects.create(name='Room 2.1', room_type=self.room_type_2, description='Suite 1')

    def test_rooms_filter_shows_all_rooms(self):
        """Verificar que sin filtro se muestran todas las habitaciones"""
        rooms = Room.objects.all().values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 3)

    def test_rooms_filter_search_by_name_partial_match(self):
        """Verificar que la búsqueda funciona con coincidencia parcial"""
        rooms = Room.objects.filter(name__icontains='Room 1').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 2)
        room_names = [room['name'] for room in rooms]
        self.assertIn('Room 1.1', room_names)
        self.assertIn('Room 1.2', room_names)
        self.assertNotIn('Room 2.1', room_names)

    def test_rooms_filter_search_by_exact_name(self):
        """Verificar que se puede buscar por nombre exacto"""
        rooms = Room.objects.filter(name__icontains='Room 2.1').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 1)
        self.assertEqual(list(rooms)[0]['name'], 'Room 2.1')

    def test_rooms_filter_search_no_results(self):
        """Verificar que búsqueda sin resultados devuelve lista vacía"""
        rooms = Room.objects.filter(name__icontains='Inexistente').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 0)

    def test_rooms_filter_search_case_insensitive(self):
        """Verificar que la búsqueda es case-insensitive"""
        rooms = Room.objects.filter(name__icontains='room 1').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 2)

    def test_rooms_filter_search_empty_string(self):
        """Verificar que un string vacío muestra todas las habitaciones"""
        rooms = Room.objects.filter(name__icontains='').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 3)

    def test_room_search_form_is_valid(self):
        """Verificar que el formulario se puede crear correctamente"""
        form = RoomSearchForm()
        self.assertIsNotNone(form)
        # Verificar que tiene los campos esperados
        self.assertIn('name', form.fields)


# Tests para verificar el cálculo del porcentaje de ocupación en la vista DashboardView
class OccupationPercentageTest(TestCase):
    """Tests para verificar el cálculo del porcentaje de ocupación"""
    
    def setUp(self):
        """Crear datos de prueba"""
        # Crear tipo de habitación
        self.room_type = Room_type.objects.create(name='Estándar', price=100, max_guests=2)
        
        # Crear 10 habitaciones
        self.rooms = []
        for i in range(10):
            room = Room.objects.create(
                name=f'Room {i+1}',
                room_type=self.room_type,
                description=f'Habitación {i+1}'
            )
            self.rooms.append(room)
        
        # Crear cliente de prueba
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='test@example.com',
            phone='123456789'
        )
    
    def test_occupation_percentage_zero_bookings(self):
        """Verificar que con 0 reservas el porcentaje es 0%"""
        # No crear reservas
        confirmed_bookings = Booking.objects.exclude(state="DEL").count()
        total_rooms = Room.objects.count()
        ocuppation_percentage = (confirmed_bookings / total_rooms * 100) if total_rooms > 0 else 0
        ocuppation_percentage = round(ocuppation_percentage, 2)
        
        self.assertEqual(confirmed_bookings, 0)
        self.assertEqual(total_rooms, 10)
        self.assertEqual(ocuppation_percentage, 0.0)
    
    def test_occupation_percentage_half_occupancy(self):
        """Verificar que con 5 reservas de 10 habitaciones es 50%"""
        # Crear 5 reservas confirmadas
        for i in range(5):
            Booking.objects.create(
                room=self.rooms[i],
                customer=self.customer,
                checkin=date.today(),
                checkout=date.today(),
                guests=1,
                total=100.0,
                code=f'CODE{i:04d}',
                state='NEW'  # NEW es confirmada
            )
        
        confirmed_bookings = Booking.objects.exclude(state="DEL").count()
        total_rooms = Room.objects.count()
        ocuppation_percentage = (confirmed_bookings / total_rooms * 100) if total_rooms > 0 else 0
        ocuppation_percentage = round(ocuppation_percentage, 2)
        
        self.assertEqual(confirmed_bookings, 5)
        self.assertEqual(total_rooms, 10)
        self.assertEqual(ocuppation_percentage, 50.0)
    
    def test_occupation_percentage_full_occupancy(self):
        """Verificar que con todas las habitaciones ocupadas es 100%"""
        # Crear 10 reservas confirmadas
        for i in range(10):
            Booking.objects.create(
                room=self.rooms[i],
                customer=self.customer,
                checkin=date.today(),
                checkout=date.today(),
                guests=1,
                total=100.0,
                code=f'CODE{i:04d}',
                state='NEW'  # NEW es confirmada
            )
        
        confirmed_bookings = Booking.objects.exclude(state="DEL").count()
        total_rooms = Room.objects.count()
        ocuppation_percentage = (confirmed_bookings / total_rooms * 100) if total_rooms > 0 else 0
        ocuppation_percentage = round(ocuppation_percentage, 2)
        
        self.assertEqual(confirmed_bookings, 10)
        self.assertEqual(total_rooms, 10)
        self.assertEqual(ocuppation_percentage, 100.0)
    
    def test_occupation_percentage_excludes_deleted_bookings(self):
        """Verificar que las reservas eliminadas no se cuentan"""
        # Crear 5 reservas confirmadas
        for i in range(5):
            Booking.objects.create(
                room=self.rooms[i],
                customer=self.customer,
                checkin=date.today(),
                checkout=date.today(),
                guests=1,
                total=100.0,
                code=f'CODE{i:04d}',
                state='NEW'  # NEW es confirmada
            )
        
        # Crear 3 reservas eliminadas
        for i in range(5, 8):
            Booking.objects.create(
                room=self.rooms[i],
                customer=self.customer,
                checkin=date.today(),
                checkout=date.today(),
                guests=1,
                total=100.0,
                code=f'CODE{i:04d}',
                state='DEL' 
            )
        
        confirmed_bookings = Booking.objects.exclude(state="DEL").count()
        total_rooms = Room.objects.count()
        ocuppation_percentage = (confirmed_bookings / total_rooms * 100) if total_rooms > 0 else 0
        ocuppation_percentage = round(ocuppation_percentage, 2)
        
        # Solo las 5 confirmadas se cuentan, no las 3 eliminadas
        self.assertEqual(confirmed_bookings, 5)
        self.assertEqual(total_rooms, 10)
        self.assertEqual(ocuppation_percentage, 50.0)
    

# Tests para verificar la funcionalidad de edición de fechas en la vista EditBookingDatesView
class EditBookingDatesFormTest(TestCase):
    """Tests para el formulario BookingDatesForm"""
    
    def test_booking_dates_form_has_fields(self):
        """Verificar que el formulario tiene los campos checkin y checkout"""
        form = BookingDatesForm()
        self.assertIn('checkin', form.fields)
        self.assertIn('checkout', form.fields)
        self.assertEqual(len(form.fields), 2)
    
    def test_booking_dates_form_labels(self):
        """Verificar las etiquetas del formulario"""
        form = BookingDatesForm()
        self.assertEqual(form.fields['checkin'].label, 'Fecha de entrada')
        self.assertEqual(form.fields['checkout'].label, 'Fecha de salida')
    
    def test_booking_dates_form_is_valid_with_correct_dates(self):
        """Verificar que el formulario es válido con fechas válidas"""
        tomorrow = date.today() + timedelta(days=1)
        next_week = date.today() + timedelta(days=7)
        
        form = BookingDatesForm(data={
            'checkin': tomorrow.strftime('%Y-%m-%d'),
            'checkout': next_week.strftime('%Y-%m-%d')
        })
        self.assertTrue(form.is_valid())


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EditBookingDatesViewTest(TestCase):
    """Tests para la vista de editar fechas de reserva"""
    
    def setUp(self):
        """Crear datos de prueba"""
        self.client = Client()
        
        # Crear tipo de habitación
        self.room_type = Room_type.objects.create(name='Estándar', price=100, max_guests=2)
        
        # Crear habitación
        self.room = Room.objects.create(
            name='Room 101',
            room_type=self.room_type,
            description='Habitación de prueba'
        )
        
        # Crear cliente
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='test@example.com',
            phone='123456789'
        )
        
        # Crear reserva base
        self.checkin = date.today() + timedelta(days=5)
        self.checkout = date.today() + timedelta(days=10)
        
        self.booking = Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=self.checkin,
            checkout=self.checkout,
            guests=2,
            total=500.0,
            code='TEST0001',
            state='NEW'
        )
    
    def test_edit_booking_dates_get_request(self):
        """Verificar que GET muestra el formulario correctamente"""
        response = self.client.get(reverse('edit_booking_dates', args=[self.booking.id]))
        self.assertEqual(response.status_code, 200)
        self.assertIn('dates_form', response.context)
        self.assertIn('booking', response.context)
        self.assertEqual(response.context['booking'].id, self.booking.id)
    
    def test_edit_booking_dates_post_success(self):
        """Verificar que POST actualiza las fechas correctamente"""
        new_checkin = date.today() + timedelta(days=15)
        new_checkout = date.today() + timedelta(days=20)
        
        response = self.client.post(
            reverse('edit_booking_dates', args=[self.booking.id]),
            data={
                'checkin': new_checkin.strftime('%Y-%m-%d'),
                'checkout': new_checkout.strftime('%Y-%m-%d')
            }
        )
        
        # Verificar redirección
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/')
        
        # Verificar que se actualizaron las fechas
        updated_booking = Booking.objects.get(id=self.booking.id)
        self.assertEqual(updated_booking.checkin, new_checkin)
        self.assertEqual(updated_booking.checkout, new_checkout)
    
    def test_edit_booking_dates_conflict_detection(self):
        """Verificar que se detectan conflictos de disponibilidad"""
        # Crear otra reserva que ocupa las fechas
        conflicting_checkin = date.today() + timedelta(days=16)
        conflicting_checkout = date.today() + timedelta(days=18)
        
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=conflicting_checkin,
            checkout=conflicting_checkout,
            guests=2,
            total=200.0,
            code='TEST0002',
            state='NEW'
        )
        
        # Intentar editar a fechas conflictivas
        new_checkin = date.today() + timedelta(days=15)
        new_checkout = date.today() + timedelta(days=19)
        
        response = self.client.post(
            reverse('edit_booking_dates', args=[self.booking.id]),
            data={
                'checkin': new_checkin.strftime('%Y-%m-%d'),
                'checkout': new_checkout.strftime('%Y-%m-%d')
            }
        )
        
        # Verificar que NO se redirige
        self.assertEqual(response.status_code, 200)
        
        # Verificar que muestra el error
        self.assertIn('dates_form', response.context)
        form = response.context['dates_form']
        self.assertFalse(form.is_valid())
        # Verificar que contiene el mensaje de error específico
        self.assertIn('No hay disponibilidad para las fechas seleccionadas', 
                     str(response.context['dates_form'].non_field_errors()))


    def test_edit_booking_dates_does_not_check_deleted_bookings(self):
        """Verificar que NO valida contra reservas canceladas"""
        # Crear una reserva cancelada que ocuparía las nuevas fechas
        deleted_checkin = date.today() + timedelta(days=15)
        deleted_checkout = date.today() + timedelta(days=20)
        
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=deleted_checkin,
            checkout=deleted_checkout,
            guests=2,
            total=500.0,
            code='TEST0003',
            state='DEL'
        )
        
        # Intentar editar a las mismas fechas que la reserva cancelada
        new_checkin = date.today() + timedelta(days=15)
        new_checkout = date.today() + timedelta(days=20)
        
        response = self.client.post(
            reverse('edit_booking_dates', args=[self.booking.id]),
            data={
                'checkin': new_checkin.strftime('%Y-%m-%d'),
                'checkout': new_checkout.strftime('%Y-%m-%d')
            }
        )
        
        # Debe permitir porque la reserva cancelada no cuenta
        self.assertEqual(response.status_code, 302)
    
    def test_edit_booking_dates_partial_overlap_detection(self):
        """Verificar detección de solapamiento parcial"""
        # Crear otra reserva
        other_checkin = date.today() + timedelta(days=17)
        other_checkout = date.today() + timedelta(days=22)
        
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=other_checkin,
            checkout=other_checkout,
            guests=2,
            total=500.0,
            code='TEST0004',
            state='NEW'
        )
        
        # Intentar editar a fechas que se solapan parcialmente
        new_checkin = date.today() + timedelta(days=15)
        new_checkout = date.today() + timedelta(days=18)  # Solape en día 17-18
        
        response = self.client.post(
            reverse('edit_booking_dates', args=[self.booking.id]),
            data={
                'checkin': new_checkin.strftime('%Y-%m-%d'),
                'checkout': new_checkout.strftime('%Y-%m-%d')
            }
        )
        
        # Debe detectar el conflicto
        self.assertEqual(response.status_code, 200)
        self.assertIn('No hay disponibilidad para las fechas seleccionadas', 
                     str(response.context['dates_form'].non_field_errors()))
    
    def test_edit_booking_dates_available_after_other_booking(self):
        """Verificar que permite fechas después de otra reserva"""
        # Crear otra reserva que termina el día 15
        other_checkin = date.today() + timedelta(days=11)
        other_checkout = date.today() + timedelta(days=15)
        
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=other_checkin,
            checkout=other_checkout,
            guests=2,
            total=400.0,
            code='TEST0005',
            state='NEW'
        )
        
        # Editar a fechas que empiezan después (día 15 en adelante)
        new_checkin = date.today() + timedelta(days=15)
        new_checkout = date.today() + timedelta(days=20)
        
        response = self.client.post(
            reverse('edit_booking_dates', args=[self.booking.id]),
            data={
                'checkin': new_checkin.strftime('%Y-%m-%d'),
                'checkout': new_checkout.strftime('%Y-%m-%d')
            }
        )
        self.assertEqual(response.status_code, 302)

