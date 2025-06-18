from django.db.models import F, Q, Count, Sum
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import ensure_csrf_cookie

from .form_dates import Ymd
from .forms import *
from .models import Room
from .reservation_code import generate
from django.http import QueryDict
from django.contrib import messages
from django.utils.dateparse import parse_date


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

class EditBookingReservationView(View):
    def get(self, request, pk):
        booking = Booking.objects.get(id=pk)
        booking_form = BookingForm(prefix="booking", instance=booking)
        customer_form = CustomerForm(prefix="customer", instance=booking.customer)

        checkin = request.GET.get('checkin') or booking.checkin.strftime('%Y-%m-%d')
        checkout = request.GET.get('checkout') or booking.checkout.strftime('%Y-%m-%d')
        guests = request.GET.get('guests') or booking.guests

        mostrar_resultados = 'checkin' in request.GET and 'checkout' in request.GET and 'guests' in request.GET

        total_dias = 0
        rooms = []
        total_rooms = []
        data = {}
        url_query = ''

        if mostrar_resultados:
            dias = Ymd.Ymd(checkin)
            dias2 = Ymd.Ymd(checkout)
            total_dias = max(dias2 - dias, 0)

            filters = {'room_type__max_guests__gte': guests}
            exclude = {
                'booking__checkin__lt': checkout,
                'booking__checkout__gt': checkin,
                'booking__state__exact': "NEW"
            }

            rooms = Room.objects.filter(**filters).exclude(**exclude).annotate(
                total=total_dias * F('room_type__price')
            ).order_by("room_type__max_guests", "name")

            total_rooms = Room.objects.filter(**filters).exclude(**exclude).values(
                "room_type__name", "room_type"
            ).annotate(total=Count('room_type')).order_by("room_type__max_guests")

            data = {'total_days': total_dias}
            url_query = QueryDict(mutable=True)
            url_query.update({'checkin': checkin, 'checkout': checkout, 'guests': guests})
            url_query = url_query.urlencode()

        tipo_habitacion = booking.room.room_type.name if booking.room and booking.room.room_type else ''

        context = {
            'booking_form': booking_form,
            'customer_form': customer_form,
            'booking': booking,
            'dias': total_dias,
            'checkin': checkin,
            'checkout': checkout,
            'huespedes': guests,
            'tipo_habitacion': tipo_habitacion,
            'customer': booking.customer,
            'mostrar_resultados': mostrar_resultados
        }

        if mostrar_resultados:
            context.update({
                'rooms': rooms,
                'total_rooms': total_rooms,
                'query': {'checkin': checkin, 'checkout': checkout, 'guests': guests},
                'url_query': url_query,
                'data': data
            })

        return render(request, "edit_booking_reservation.html", context)

    @method_decorator(ensure_csrf_cookie)
    def post(self, request, pk):
        try:
            booking = Booking.objects.get(id=pk)
        except Booking.DoesNotExist:
            messages.error(request, "Reserva no encontrada.")
            return redirect('edit_booking_reservation', pk=pk)

        new_room_id = request.POST.get('booking-room')
        if not new_room_id:
            messages.error(request, "No se seleccionó ninguna habitación.")
            return redirect('edit_booking_reservation', pk=pk)

        # Validar que la habitación exista
        try:
            new_room = Room.objects.get(id=new_room_id)
        except Room.DoesNotExist:
            messages.error(request, "La habitación seleccionada no existe.")
            return redirect('edit_booking_reservation', pk=pk)

        # Validar fechas
        checkin_str = request.POST.get('booking-checkin')
        checkout_str = request.POST.get('booking-checkout')
        checkin = parse_date(checkin_str)
        checkout = parse_date(checkout_str)

        if not checkin or not checkout or checkin >= checkout:
            messages.error(request, "Fechas inválidas.")
            return redirect('edit_booking_reservation', pk=pk)

        # Validar número de huéspedes
        try:
            guests = int(request.POST.get('booking-guests'))
            if guests < 1 or guests > 4:
                raise ValueError
        except (TypeError, ValueError):
            messages.error(request, "Número de huéspedes inválido.")
            return redirect('edit_booking_reservation', pk=pk)

        overlapping = Booking.objects.filter(
            room=new_room,
            state="NEW",
            checkin__lt=checkout,
            checkout__gt=checkin
        ).exclude(pk=booking.pk)

        if overlapping.exists():
            messages.error(request, "La habitación seleccionada no está disponible en esas fechas.")
            return redirect('edit_booking_reservation', pk=pk)

        booking.room = new_room
        booking.checkin = checkin
        booking.checkout = checkout
        booking.guests = guests

        total_dias = (checkout - checkin).days
        booking.total = total_dias * new_room.room_type.price

        booking.save()

        messages.success(request, "Reserva actualizada correctamente.")
        return redirect('home')

class DashboardView(View):
    def get(self, request):
        from datetime import date, time, datetime
        today = date.today()

        # get bookings created today
        today_min = datetime.combine(today, time.min)
        today_max = datetime.combine(today, time.max)
        today_range = (today_min, today_max)
        new_bookings = (Booking.objects
                        .filter(created__range=today_range)
                        .values("id")
                        ).count()

        # get incoming guests
        incoming = (Booking.objects
                    .filter(checkin=today)
                    .exclude(state="DEL")
                    .values("id")
                    ).count()

        # get outcoming guests
        outcoming = (Booking.objects
                     .filter(checkout=today)
                     .exclude(state="DEL")
                     .values("id")
                     ).count()

        # get outcoming guests
        invoiced = (Booking.objects
                    .filter(created__range=today_range)
                    .exclude(state="DEL")
                    .aggregate(Sum('total'))
                    )

        # preparing context data
        dashboard = {
            'new_bookings': new_bookings,
            'incoming_guests': incoming,
            'outcoming_guests': outcoming,
            'invoiced': invoiced

        }

        context = {
            'dashboard': dashboard
        }
        return render(request, "dashboard.html", context)


class RoomDetailsView(View):
    def get(self, request, pk):
        # renders room details
        room = Room.objects.get(id=pk)
        bookings = room.booking_set.all()
        context = {
            'room': room,
            'bookings': bookings}
        print(context)
        return render(request, "room_detail.html", context)


class RoomsView(View):
    def get(self, request):
        # renders a list of rooms
        rooms = Room.objects.all().values("name", "room_type__name", "id")
        context = {
            'rooms': rooms
        }
        return render(request, "rooms.html", context)
