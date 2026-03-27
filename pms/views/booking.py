from django.shortcuts import render, redirect
from django.views import View
from django.db import transaction
from ..models import Room, Booking
from ..forms import CustomerForm, BookingForm, BookingFormExcluded, BookingDateForm
from ..form_dates import Ymd
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils.decorators import method_decorator
from ..reservation_code import generate
from ..services.booking_service import is_room_available


class HomeView(View):
    def get(self, request):
        bookings = Booking.objects.all().order_by("-created")
        context = {'bookings': bookings}
        return render(request, "home.html", context)


class BookingView(View):
    @method_decorator(ensure_csrf_cookie)
    def post(self, request, pk):
        customer_form = CustomerForm(request.POST, prefix="customer")
        if customer_form.is_valid():
            customer = customer_form.save()
            temp_POST = request.POST.copy()
            temp_POST.update({
                'booking-customer': customer.id,
                'booking-room': pk,
                'booking-code': generate.get()
            })
            booking_form = BookingForm(temp_POST, prefix="booking")
            if booking_form.is_valid():
                booking_form.save()
        return redirect('/')

    def get(self, request, pk):
        query = request.GET.dict()
        room = Room.objects.get(id=pk)
        checkin = Ymd.Ymd(query['checkin'])
        checkout = Ymd.Ymd(query['checkout'])
        total_days = checkout - checkin
        total = total_days * room.room_type.price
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
    def get(self, request, pk):
        booking = Booking.objects.get(id=pk)
        context = {'booking': booking}
        return render(request, "delete_booking.html", context)

    def post(self, request, pk):
        Booking.objects.filter(id=pk).update(state="DEL")
        return redirect("/")


class EditBookingView(View):
    def get(self, request, pk):
        booking = Booking.objects.get(id=pk)
        booking_form = BookingForm(prefix="booking", instance=booking)
        customer_form = CustomerForm(prefix="customer", instance=booking.customer)
        context = {
            'booking_form': booking_form,
            'customer_form': customer_form
        }
        return render(request, "edit_booking.html", context)

    @method_decorator(ensure_csrf_cookie)
    def post(self, request, pk):
        booking = Booking.objects.get(id=pk)
        customer_form = CustomerForm(request.POST, prefix="customer", instance=booking.customer)
        if customer_form.is_valid():
            customer_form.save()
            return redirect("/")


class EditBookingDateView(View):
    def _render_form(self, booking, date_form):
        """Helper para renderizar el formulario con contexto consistente."""
        context = {
            'booking': booking,
            'date_form': date_form
        }
        return render(self.request, "edit_booking_date.html", context)

    def get(self, request, pk):
        self.request = request
        booking = Booking.objects.get(id=pk)
        date_form = BookingDateForm(instance=booking)
        return self._render_form(booking, date_form)

    def post(self, request, pk):
        self.request = request
        with transaction.atomic():
            # Lock la reserva para evitar condiciones de carrera
            booking = Booking.objects.select_for_update().get(id=pk)
            date_form = BookingDateForm(request.POST, instance=booking)

            if date_form.is_valid():
                new_checkin = date_form.cleaned_data['checkin']
                new_checkout = date_form.cleaned_data['checkout']

                # Validar disponibilidad dentro del lock (seguro en concurrencia)
                if not is_room_available(booking.room, new_checkin, new_checkout, exclude_booking_id=booking.id):
                    date_form.add_error(None, "No hay disponibilidad para las fechas seleccionadas para esta habitación.")
                    return self._render_form(booking, date_form)

                date_form.save()
                return redirect('/')

            return self._render_form(booking, date_form)
