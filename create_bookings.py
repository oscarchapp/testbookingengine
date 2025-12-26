# testbookingengine/create_bookings.py
#!/usr/bin/env python
import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'chapp.settings')

# Añadir el directorio actual al path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

try:
    django.setup()
    print("✅ Django configurado correctamente")
except Exception as e:
    print(f"❌ Error configurando Django: {e}")
    sys.exit(1)

# Ahora el código para crear reservas
import random
from datetime import date, timedelta
from django.utils import timezone

print("="*70)
print("🚀 CREANDO RESERVAS PARA EL DASHBOARD")
print("="*70)

from pms.models import Room, Booking

# Primero verificar si existe Customer
try:
    from pms.models import Customer
    HAS_CUSTOMER = True
    print("✅ Modelo Customer encontrado")
except ImportError:
    HAS_CUSTOMER = False
    print("⚠️  Modelo Customer no encontrado")

# Fecha actual
today = date.today()
print(f"📅 Fecha: {today.strftime('%d/%m/%Y')}")

# Verificar habitaciones
rooms = Room.objects.all()
if not rooms.exists():
    print("❌ No hay habitaciones. Crea algunas primero.")
    sys.exit(1)

print(f"🛏️  Habitaciones: {rooms.count()}")

# 1. CREAR CUSTOMERS SI ES NECESARIO
customer = None
if HAS_CUSTOMER:
    customers = Customer.objects.all()
    if not customers.exists():
        print("👤 Creando customers...")
        customer = Customer.objects.create(
            name="Cliente Demo",
            email="demo@example.com",
            phone="123456789"
        )
        print(f"✅ Customer creado: {customer.name}")
    else:
        customer = customers.first()
        print(f"✅ Usando customer: {customer.name}")

# 2. LIMPIAR RESERVAS EXISTENTES (opcional)
existing = Booking.objects.count()
if existing > 0:
    print(f"🗑️  Eliminando {existing} reservas existentes...")
    Booking.objects.all().delete()

# 3. CREAR RESERVAS BÁSICAS
print("\n📅 Creando reservas...")
booking_count = 0

try:
    # Crear 15 reservas activas para hoy
    for i in range(min(15, rooms.count())):
        room = rooms[i]
        
        # Fechas que incluyen hoy
        checkin = today - timedelta(days=random.randint(0, 2))
        checkout = today + timedelta(days=random.randint(1, 4))
        
        # Datos de la reserva
        booking_data = {
            'code': f"ACT{i+1:03d}",
            'room': room,
            'checkin': checkin,
            'checkout': checkout,
            'total': random.randint(80, 200),
            'state': 'CONFIRMED',
            'guests': random.randint(1, 3),
            'created': timezone.now() - timedelta(days=1),
        }
        
        # Añadir customer si existe
        if customer:
            booking_data['customer'] = customer
        
        # Crear reserva
        booking = Booking.objects.create(**booking_data)
        booking_count += 1
        print(f"   ✓ {booking.code}: {room.name}")
        
except Exception as e:
    print(f"❌ Error creando reserva: {e}")
    print("Intentando crear sin customer...")
    
    # Intentar sin customer
    try:
        for i in range(min(5, rooms.count())):
            room = rooms[i]
            
            booking = Booking.objects.create(
                code=f"TEST{i}",
                room=room,
                checkin=today,
                checkout=today + timedelta(days=2),
                total=100,
                state='CONFIRMED',
                guests=2,
                created=timezone.now()
            )
            booking_count += 1
            print(f"   ✓ {booking.code}: {room.name}")
    except Exception as e2:
        print(f"❌ Error grave: {e2}")
        print("\n🔧 El modelo Booking necesita estos campos:")
        for field in Booking._meta.fields:
            if not field.null and not field.has_default():
                print(f"  • {field.name} ({field.get_internal_type()})")

# 4. VERIFICAR RESULTADO
print("\n" + "="*70)
print("📊 RESULTADO")
print("="*70)

total = Booking.objects.count()
print(f"📅 Reservas creadas: {total}")

if total > 0:
    # Calcular ocupación
    active = Booking.objects.filter(
        checkin__lte=today,
        checkout__gte=today,
        state='CONFIRMED'
    ).count()
    
    occupancy = (active / rooms.count() * 100) if rooms.count() > 0 else 0
    
    print(f"\n📈 Estadísticas:")
    print(f"   • Habitaciones ocupadas: {active}/{rooms.count()}")
    print(f"   • Ocupación: {occupancy:.1f}%")
    print(f"   • Check-ins hoy: {Booking.objects.filter(checkin=today).count()}")
    print(f"   • Check-outs hoy: {Booking.objects.filter(checkout=today).count()}")
    
    print(f"\n🌐 Ahora ve a: http://localhost:8000/dashboard/")
else:
    print("❌ No se crearon reservas")
    print("\n💡 Solución alternativa:")
    print("   1. Modifica views.py para mostrar datos demo")
    print("   2. Verifica los campos requeridos de Booking")

print("="*70)