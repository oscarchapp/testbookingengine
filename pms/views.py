from django.db.models import F, Q, Count, Sum
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import ensure_csrf_cookie

from .form_dates import Ymd
from .forms import *
from .models import Room, Booking
from .reservation_code import generate

import logging

logger = logging.getLogger(__name__)


def build_dashboard():
    """Compute dashboard metrics and return a dict ready for the template."""
    from datetime import date, time, datetime
    today = date.today()

    # get bookings created today
    today_min = datetime.combine(today, time.min)
    today_max = datetime.combine(today, time.max)
    today_range = (today_min, today_max)

    new_bookings = Booking.objects.filter(created__range=today_range).values("id").count()
    incoming = Booking.objects.filter(checkin=today).exclude(state="DEL").values("id").count()
    outcoming = Booking.objects.filter(checkout=today).exclude(state="DEL").values("id").count()
    invoiced = Booking.objects.filter(created__range=today_range).exclude(state="DEL").aggregate(Sum('total'))

    total_confirmed = Booking.objects.filter(state="CONFIRMED").count()
    total_rooms = Room.objects.count()
    occupancy_percentage = round((total_confirmed / total_rooms) * 100, 2) if total_rooms > 0 else 0

    # debug prints
    logger.debug(f"Dashboard computed: new={new_bookings} incoming={incoming} outcoming={outcoming} invoiced={invoiced}")

    return {
        'new_bookings': new_bookings,
        'incoming_guests': incoming,
        'outcoming_guests': outcoming,
        'invoiced': invoiced,
        'occupancy_percentage': occupancy_percentage,
        'total_confirmed_bookings': total_confirmed,
        'total_rooms': total_rooms
    }


class BookingSearchView(View):
    # renders search results for bookingings
    def get(self, request):
        query = request.GET.dict()
        if (not "filter" in query):
            return redirect("/")
        bookings = (Booking.objects
                    .filter(Q(code__icontains=query['filter']) | Q(customer__name__icontains=query['filter']))
                    .order_by("-created"))
        room_search_form = RoomSearchForm()
        context = {
            'bookings': bookings,
            'form': room_search_form,
            'filter': True
        }
        return render(request, "home.html", context)


class RoomSearchView(View):
    # renders the search form
    def get(self, request):
        room_search_form = RoomSearchForm()
        context = {
            'form': room_search_form
        }

        return render(request, "booking_search_form.html", context)

    # renders the search results of available rooms by date and guests
    def post(self, request):
        query = request.POST.dict()
        # calculate number of days in the hotel
        checkin = Ymd.Ymd(query['checkin'])
        checkout = Ymd.Ymd(query['checkout'])
        total_days = checkout - checkin
        # get available rooms and total according to dates and guests
        filters = {
            'room_type__max_guests__gte': query['guests']
        }
        exclude = {
            'booking__checkin__lte': query['checkout'],
            'booking__checkout__gte': query['checkin'],
            'booking__state__exact': "NEW"
        }
        rooms = (Room.objects
                 .filter(**filters)
                 .exclude(**exclude)
                 .annotate(total=total_days * F('room_type__price'))
                 .order_by("room_type__max_guests", "name")
                 )
        total_rooms = (Room.objects
                       .filter(**filters)
                       .values("room_type__name", "room_type")
                       .exclude(**exclude)
                       .annotate(total=Count('room_type'))
                       .order_by("room_type__max_guests"))
        # prepare context data for template
        data = {
            'total_days': total_days
        }
        # pass the actual url query to the template
        url_query = request.POST.urlencode()
        context = {
            "rooms": rooms,
            "total_rooms": total_rooms,
            "query": query,
            "url_query": url_query,
            "data": data
        }
        return render(request, "search.html", context)


class HomeView(View):
    # renders home page with all the bookingings order by date of creation
    def get(self, request):
        bookings = Booking.objects.all().order_by("-created")
        context = {
            'bookings': bookings
        }
        return render(request, "home.html", context)


class BookingView(View):
    @method_decorator(ensure_csrf_cookie)
    def post(self, request, pk):
        # check if customer form is ok
        customer_form = CustomerForm(request.POST, prefix="customer")
        if customer_form.is_valid():
            # save customer data
            customer = customer_form.save()
            # add the customer id to the booking form
            temp_POST = request.POST.copy()
            temp_POST.update({
                'booking-customer': customer.id,
                'booking-room': pk,
                'booking-code': generate.get()})
            # if ok, save booking data
            booking_form = BookingForm(temp_POST, prefix="booking")
            if booking_form.is_valid():
                booking_form.save()
        return redirect('/')

    def get(self, request, pk):
        # renders the form for booking confirmation.
        # It returns 2 forms, the one with the booking info is hidden
        # The second form is for the customer information

        query = request.GET.dict()
        room = Room.objects.get(id=pk)
        checkin = Ymd.Ymd(query['checkin'])
        checkout = Ymd.Ymd(query['checkout'])
        total_days = checkout - checkin
        total = total_days * room.room_type.price  # total amount to be paid
        query['total'] = total
        url_query = request.GET.urlencode()
        booking_form = BookingFormExcluded(prefix="booking", initial=query)
        customer_form = CustomerForm(prefix="customer")
        context = {
            "url_query": url_query,
            "room": room,
            "booking_form": booking_form,
            "customer_form": customer_form
        }
        return render(request, "booking.html", context)


class DeleteBookingView(View):
    # renders the booking deletion form
    def get(self, request, pk):
        booking = Booking.objects.get(id=pk)
        context = {
            'booking': booking
        }
        return render(request, "delete_booking.html", context)

    # deletes the booking
    def post(self, request, pk):
        Booking.objects.filter(id=pk).update(state="DEL")
        return redirect("/")


class EditBookingView(View):
    # renders the booking edition form
    def get(self, request, pk):
        booking = Booking.objects.get(id=pk)
        booking_form = BookingForm(prefix="booking", instance=booking)
        customer_form = CustomerForm(prefix="customer", instance=booking.customer)
        context = {
            'booking_form': booking_form,
            'customer_form': customer_form

        }
        return render(request, "edit_booking.html", context)

    # updates the customer form
    @method_decorator(ensure_csrf_cookie)
    def post(self, request, pk):
        booking = Booking.objects.get(id=pk)
        customer_form = CustomerForm(request.POST, prefix="customer", instance=booking.customer)
        if customer_form.is_valid():
            customer_form.save()
            return redirect("/")


class DashboardView(View):
    def get(self, request):
        from datetime import date,time,datetime 
        today = date.today()

         # DEBUG: Imprimir fecha actual
        logger.debug("\n" + "="*60)
        logger.debug(f"📊 DASHBOARD DEBUG - {today}")
        logger.debug("="*60)

        # get bookings created today
        today_min = datetime.combine(today, time.min)
        today_max = datetime.combine(today, time.max)
        today_range = (today_min, today_max)
        new_bookings = (Booking.objects
                        .filter(created__range=today_range)
                        .values("id")
                        ).count()
        
        logger.debug(f"1. Reservas nuevas hoy: {new_bookings}")

        # get incoming guests
        incoming = (Booking.objects
                    .filter(checkin=today)
                    .exclude(state="DEL")
                    .values("id")
                    ).count()
        
        logger.debug(f"2. Huéspedes entrantes hoy: {incoming}")

         # get outcoming guests
        outcoming = (Booking.objects
                     .filter(checkout=today)
                     .exclude(state="DEL")
                     .values("id")
                     ).count()
        
        logger.debug(f"3. Huéspedes salientes hoy: {outcoming}")

        # get outcoming guests
        invoiced = (Booking.objects
                    .filter(created__range=today_range)
                    .exclude(state="DEL")
                    .aggregate(Sum('total'))
                    )
        
        logger.debug(f"4. Facturación hoy: {invoiced}")

        # ============================================
        # NUEVO: DATOS PARA % OCUPACIÓN
        # ============================================
        total_confirmed = Booking.objects.filter(state="CONFIRMED").count()
        logger.debug(f"   • Reservas confirmadas totales: {total_confirmed}")

        # Reservas ACTIVAS HOY (la forma correcta)  
        active_today = Booking.objects.filter(
            checkin__lte=today,      # checkin es hoy o antes
            checkout__gte=today,     # checkout es hoy o después
            state="CONFIRMED"
        ).count()
        logger.debug(f"   • Reservas activas HOY: {active_today}")

        # Ejemplos de reservas activas
        active_bookings = Booking.objects.filter(
            checkin__lte=today,
            checkout__gte=today,
            state="CONFIRMED"
        )[:3]
        logger.debug(f"   • Ejemplos de reservas activas hoy:")
        for booking in active_bookings:
            logger.debug(f"     - {booking.code}: {booking.room.name} ({booking.checkin} a {booking.checkout})")

        # Total de habitaciones
        total_rooms = Room.objects.count()
        logger.debug(f"   • Total habitaciones: {total_rooms}")

        # Calcular % ocupación CORRECTO
        if total_rooms > 0:
            occupancy_percentage = (total_confirmed / total_rooms) * 100
            occupancy_percentage = round(occupancy_percentage, 2)
        else:
            occupancy_percentage = 0

        logger.debug(f"   • % Ocupación calculado: {occupancy_percentage}%")
        logger.debug(f"     (Fórmula: {total_confirmed} / {total_rooms} × 100)")
        logger.debug("="*60 + "\n")

        # Preparando context data CORREGIDO
        dashboard = {
            'new_bookings': new_bookings,
            'incoming_guests': incoming,
            'outcoming_guests': outcoming,
            'invoiced': invoiced,
            'occupancy_percentage': occupancy_percentage,
            'active_bookings': active_today,  # ← NUEVO
            'total_rooms': total_rooms,
            'total_confirmed_bookings': total_confirmed
        }

        # Render the dashboard template
        context = {'dashboard': dashboard}
        return render(request, "dashboard.html", context)
       

class RoomDetailsView(View):
    def get(self, request, pk):
        # renders room details
        room = Room.objects.get(id=pk)
        bookings = room.booking_set.all()
        context = {
            'room': room,
            'bookings': bookings}
        logger.debug(f"RoomDetails context: {context}")
        return render(request, "room_detail.html", context)


class DashboardDebugView(View):
    """Vista temporal solo para debugging"""
    def get(self, request):
        dashboard = build_dashboard()
        from datetime import date
        debug_lines = []
        debug_lines.append("\n" + "="*60)
        debug_lines.append(f"📊 DASHBOARD DEBUG VIEW - {date.today()}")
        debug_lines.append("="*60)

        debug_lines.append(f"1. Reservas nuevas hoy: {dashboard.get('new_bookings')}")
        debug_lines.append(f"2. Huéspedes entrantes hoy: {dashboard.get('incoming_guests')}")
        debug_lines.append(f"3. Huéspedes salientes hoy: {dashboard.get('outcoming_guests')}")
        debug_lines.append(f"4. Facturación hoy: {dashboard.get('invoiced')}")

        debug_lines.append("\n📈 DATOS PARA % OCUPACIÓN:")
        debug_lines.append(f"   • Reservas confirmadas totales: {dashboard.get('total_confirmed_bookings')}")

        confirmed_bookings = Booking.objects.filter(state="CONFIRMED")[:3]
        debug_lines.append(f"   • Ejemplos de reservas confirmadas:")
        for booking in confirmed_bookings:
            debug_lines.append(f"     - {booking.code}: {booking.room.name} ({booking.checkin} a {booking.checkout})")

        total_rooms = dashboard.get('total_rooms')
        debug_lines.append(f"   • Total habitaciones: {total_rooms}")

        some_rooms = Room.objects.all()[:3]
        debug_lines.append(f"   • Ejemplos de habitaciones:")
        for room in some_rooms:
            debug_lines.append(f"     - {room.name}: {room.room_type.name}")

        for line in debug_lines:
            print(line)

        debug_output = "\n".join(debug_lines)
        context = {'dashboard': dashboard, 'debug_output': debug_output}
        return render(request, "dashboard_debug.html", context)


class RoomsView(View):
    def get(self, request):
        # Obtener parámetro de búsqueda del formulario
        search_query = request.GET.get('search', '')
        
        # Obtener todas las habitaciones
        rooms = Room.objects.all().values("name", "room_type__name", "id")
        
        # Aplicar filtro si hay búsqueda
        if search_query:
            rooms = rooms.filter(name__icontains=search_query)
        
        # Preparar contexto
        context = {
            'rooms': rooms,
            'search_query': search_query  # IMPORTANTE: pasar al template
        }
        
        return render(request, "rooms.html", context)

class EditBookingDatesView(View):
    """Vista para editar solo las fechas de una reserva"""
    
    def get(self, request, pk):
        booking = Booking.objects.get(id=pk)

        # Pasar fecha mínima (hoy) al template
        min_date = date.today().strftime('%Y-%m-%d')
        
        # Formulario inicial con las fechas actuales
        initial_data = {
            'checkin': booking.checkin.strftime('%Y-%m-%d'),
            'checkout': booking.checkout.strftime('%Y-%m-%d'),
        }
        
        form = BookingDatesForm(initial=initial_data)
        context = {
            'booking': booking,
            'form': form,
            'error': None
        }
        return render(request, "edit_booking_dates.html", context)
    
    @method_decorator(ensure_csrf_cookie)
    def post(self, request, pk):
        booking = Booking.objects.get(id=pk)
        
        # Obtener fechas del request
        checkin_str = request.POST.get('checkin')
        checkout_str = request.POST.get('checkout')
        
        min_date = date.today().strftime('%Y-%m-%d')
        
        try:
            # Convertir strings a fechas
            checkin = datetime.strptime(checkin_str, '%Y-%m-%d').date()
            checkout = datetime.strptime(checkout_str, '%Y-%m-%d').date()
            
            # Validaciones manuales
            if checkin >= checkout:
                context = {
                    'booking': booking,
                    'error': 'La fecha de salida debe ser posterior a la fecha de entrada.',
                    'min_date': min_date
                }
                return render(request, "edit_booking_dates.html", context)
            
            if checkin < date.today():
                context = {
                    'booking': booking,
                    'error': 'No se pueden seleccionar fechas en el pasado.',
                    'min_date': min_date
                }
                return render(request, "edit_booking_dates.html", context)
            
            # Verificar disponibilidad
            conflicting_bookings = Booking.objects.filter(
                room=booking.room,
                checkin__lt=checkout,
                checkout__gt=checkin,
                state__in=["NEW", "CONFIRMED"]
            ).exclude(id=booking.id)
            
            if conflicting_bookings.exists():
                context = {
                    'booking': booking,
                    'error': 'No hay disponibilidad para las fechas seleccionadas.',
                    'min_date': min_date
                }
                return render(request, "edit_booking_dates.html", context)
            
            # Actualizar y recalcular
            total_days = (checkout - checkin).days
            booking.checkin = checkin
            booking.checkout = checkout
            booking.total = total_days * booking.room.room_type.price
            booking.save()
            
            return redirect('/')
            
        except ValueError:
            context = {
                'booking': booking,
                'error': 'Formato de fecha inválido. Use AAAA-MM-DD.',
                'min_date': min_date
            }
            return render(request, "edit_booking_dates.html", context)