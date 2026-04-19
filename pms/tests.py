from django.test import TestCase, RequestFactory
from django.contrib.auth.models import User
from .forms import RoomSearchForm
from .models import Room, Room_type, Booking, Customer
from datetime import date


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
    

