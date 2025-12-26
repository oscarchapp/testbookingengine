# ============================================
# 🚀 CÓDIGO CORREGIDO - CON TODOS LOS CAMPOS REQUERIDOS
# ============================================

import random
from datetime import date, timedelta
from django.utils import timezone

print("="*70)
print("📝 CREANDO RESERVAS CON TODOS LOS CAMPOS REQUERIDOS")
print("="*70)

# Importar modelos
from pms.models import Room, Booking

# Fecha actual
today = date.today()
print(f"📅 Hoy es: {today.strftime('%d/%m/%Y')}")

# Verificar que hay habitaciones
rooms = list(Room.objects.all())
print(f"🛏️  Habitaciones disponibles: {len(rooms)}")

if len(rooms) == 0:
    print("❌ ERROR: No hay habitaciones. Crea algunas primero.")
    exit()

# ============================================
# 1. VERIFICAR Y CREAR CUSTOMER SI ES NECESARIO
# ============================================
print("\n🔍 VERIFICANDO MODELO CUSTOMER...")

# Primero, intentar importar Customer
try:
    from pms.models import Customer
    print("✅ Modelo Customer encontrado")
    
    # Verificar si hay customers
    customer_count = Customer.objects.count()
    print(f"👤 Customers existentes: {customer_count}")
    
    if customer_count == 0:
        print("👤 Creando customers de prueba...")
        # Crear algunos customers
        customers_data = [
            {"name": "Juan Pérez", "email": "juan@example.com", "phone": "123456789"},
            {"name": "María García", "email": "maria@example.com", "phone": "987654321"},
            {"name": "Carlos López", "email": "carlos@example.com", "phone": "456123789"},
        ]
        
        customers = []
        for data in customers_data:
            customer = Customer.objects.create(**data)
            customers.append(customer)
            print(f"   ✓ Customer creado: {customer.name}")
    else:
        customers = list(Customer.objects.all())
        print(f"✅ Usando {len(customers)} customers existentes")
        
except ImportError:
    print("⚠️  Modelo Customer no encontrado")
    customers = []
except Exception as e:
    print(f"⚠️  Error con Customer: {e}")
    customers = []

# ============================================
# 2. CREAR RESERVAS COMPLETAS
# ============================================
print("\n📅 CREANDO RESERVAS COMPLETAS...")

reservas_creadas = 0

# Limpiar reservas existentes si las hay
existing = Booking.objects.count()
if existing > 0:
    print(f"🗑️  Eliminando {existing} reservas existentes...")
    Booking.objects.all().delete()

# Intentar crear 15 reservas activas para hoy
for i in range(15):
    try:
        # Seleccionar habitación
        room = rooms[i % len(rooms)]
        
        # Fechas aleatorias que incluyen HOY
        dias_antes = random.randint(0, 3)
        dias_despues = random.randint(1, 5)
        
        checkin = today - timedelta(days=dias_antes)
        checkout = today + timedelta(days=dias_despues)
        
        # Crear diccionario con TODOS los campos requeridos
        booking_data = {
            'code': f"ACT{i+1:03d}",
            'room': room,
            'checkin': checkin,
            'checkout': checkout,
            'total': random.randint(80, 200),
            'state': 'CONFIRMED',
            'guests': random.randint(1, 4),  # ¡CAMPO REQUERIDO!
            'created': timezone.now() - timedelta(days=1),
        }
        
        # Añadir customer si tenemos
        if customers:
            booking_data['customer'] = customers[i % len(customers)]
        else:
            # Intentar crear un customer mínimo si el campo es requerido
            try:
                # Verificar si customer es requerido
                from pms.models import Customer
                customer = Customer.objects.first()
                if not customer:
                    # Crear un customer básico
                    customer = Customer.objects.create(
                        name=f"Cliente Demo {i}",
                        email=f"demo{i}@example.com"
                    )
                booking_data['customer'] = customer
            except:
                print(f"   ⚠️  No se pudo asignar customer a reserva {i+1}")
        
        # Crear la reserva
        booking = Booking.objects.create(**booking_data)
        reservas_creadas += 1
        print(f"   ✓ {booking.code}: {room.name} ({checkin} a {checkout})")
        print(f"     Huéspedes: {booking.guests}, Customer: {booking.customer.name if booking.customer else 'N/A'}")
        
    except Exception as e:
        print(f"   ❌ Error en reserva {i+1}: {e}")
        # Mostrar qué campos intentamos
        print(f"   Datos: {list(booking_data.keys())}")

# ============================================
# 3. CREAR RESERVAS ESPECIALES PARA EL DASHBOARD
# ============================================
print("\n🎯 CREANDO RESERVAS ESPECIALES...")

# Necesitamos customers para estas reservas también
if not customers:
    try:
        from pms.models import Customer
        customer = Customer.objects.first()
        if not customer:
            customer = Customer.objects.create(name="Cliente Especial", email="especial@example.com")
        customers = [customer]
    except:
        customers = []

if customers:
    # A) CHECK-IN HOY
    for i in range(2):
        try:
            room = rooms[(i + 15) % len(rooms)]
            checkout = today + timedelta(days=random.randint(1, 5))
            
            booking = Booking.objects.create(
                code=f"IN{i+1:03d}",
                room=room,
                checkin=today,
                checkout=checkout,
                total=random.randint(80, 200),
                state='CONFIRMED',
                guests=random.randint(1, 3),
                customer=customers[i % len(customers)],
                created=today - timedelta(days=2)
            )
            print(f"   ✓ Check-in hoy: {booking.code} en {room.name}")
        except Exception as e:
            print(f"   ⚠️  Error check-in: {e}")
    
    # B) CHECK-OUT HOY
    for i in range(1):
        try:
            room = rooms[(i + 17) % len(rooms)]
            checkin = today - timedelta(days=random.randint(1, 5))
            
            booking = Booking.objects.create(
                code=f"OUT{i+1:03d}",
                room=room,
                checkin=checkin,
                checkout=today,
                total=random.randint(80, 200),
                state='CONFIRMED',
                guests=random.randint(1, 3),
                customer=customers[i % len(customers)],
                created=checkin
            )
            print(f"   ✓ Check-out hoy: {booking.code} en {room.name}")
        except Exception as e:
            print(f"   ⚠️  Error check-out: {e}")
    
    # C) RESERVAS NUEVAS HOY
    for i in range(3):
        try:
            room = rooms[(i + 18) % len(rooms)]
            checkin = today + timedelta(days=random.randint(1, 7))
            checkout = checkin + timedelta(days=random.randint(1, 5))
            
            booking = Booking.objects.create(
                code=f"NEW{i+1:03d}",
                room=room,
                checkin=checkin,
                checkout=checkout,
                total=random.randint(80, 200),
                state='CONFIRMED',
                guests=random.randint(1, 3),
                customer=customers[i % len(customers)],
                created=timezone.now()
            )
            print(f"   ✓ Reserva nueva: {booking.code} para {checkin}")
        except Exception as e:
            print(f"   ⚠️  Error reserva nueva: {e}")
else:
    print("   ⚠️  No se pueden crear reservas especiales sin customers")

# ============================================
# 4. VERIFICACIÓN FINAL
# ============================================
print("\n" + "="*70)
print("📊 RESUMEN FINAL")
print("="*70)

total_reservas = Booking.objects.count()
print(f"📅 TOTAL RESERVAS: {total_reservas}")

if total_reservas > 0:
    # Calcular ocupación
    activas_hoy = Booking.objects.filter(
        checkin__lte=today,
        checkout__gte=today,
        state="CONFIRMED"
    ).count()
    
    total_habitaciones = Room.objects.count()
    ocupacion = (activas_hoy / total_habitaciones * 100) if total_habitaciones > 0 else 0
    
    print(f"\n📈 ESTADÍSTICAS HOY:")
    print(f"   • Habitaciones ocupadas: {activas_hoy}/{total_habitaciones}")
    print(f"   • % Ocupación: {ocupacion:.1f}%")
    print(f"   • Check-ins hoy: {Booking.objects.filter(checkin=today).count()}")
    print(f"   • Check-outs hoy: {Booking.objects.filter(checkout=today).count()}")
    print(f"   • Reservas creadas hoy: {Booking.objects.filter(created__date=today).count()}")
    
    # Mostrar ejemplo
    print(f"\n📋 EJEMPLO DE RESERVAS:")
    for booking in Booking.objects.all()[:3]:
        customer_name = booking.customer.name if booking.customer else "Sin customer"
        print(f"   • {booking.code}: {booking.room.name}")
        print(f"     Customer: {customer_name}")
        print(f"     Huéspedes: {booking.guests}")
        print(f"     Fechas: {booking.checkin} → {booking.checkout}")
        print(f"     Total: €{booking.total}")
        print()
    
    print(f"\n🌐 AHORA VISITA: http://localhost:8000/dashboard/")
    print(f"💡 Deberías ver:")
    print(f"   • Ocupación: ~{ocupacion:.0f}%")
    print(f"   • Datos en todas las tarjetas")
    
else:
    print("❌ NO SE CREARON RESERVAS")
    print("\n🔧 SOLUCIÓN ALTERNATIVA:")
    print("   Si no puedes crear customers, puedes:")
    print("   1. Modificar views.py para mostrar datos demo")
    print("   2. Hacer el campo 'customer' opcional en el modelo")
    print("   3. Crear un customer por defecto")

print("="*70)