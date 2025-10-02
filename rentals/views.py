from http import client
from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from rentals.models import Cycle, Booking
from rentals.utils.notifications import send_admin_notification
from .models import Booking
from .forms import BookingForm
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponseBadRequest
import razorpay
from django.conf import settings




def home(request):
    return render(request, 'rentals/home.html')


def update_profile(request):
    return render(request, 'rentals/update_profile.html')


def cycle_list(request):
    cycles = Cycle.objects.all()
    return render(request, "rentals/cycle_list.html", {"cycles": cycles})

def cycle_detail(request, pk):
    cycle = get_object_or_404(Cycle, pk=pk)
    return render(request, "rentals/cycle_detail.html", {"cycle": cycle})


def booking_list(request):
    bookings = Booking.objects.all()
    return render(request, 'rentals/booking_list.html', {'bookings': bookings})

qs = Cycle.objects.filter(available=True)

@login_required
def booking_confirmation(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)
    return render(request, 'rentals/booking_confirmation.html', {'booking': booking})

@login_required
def create_booking(request, cycle_id):
    cycle = get_object_or_404(Cycle, id=cycle_id, available=True)  # or is_active=True if model has that

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            start_date = form.cleaned_data['start_date']
            end_date = form.cleaned_data['end_date']

            if end_date < start_date:
                messages.error(request, 'End date must be after start date.')
                return redirect('cycle_detail', pk=cycle.pk)

            days = (end_date - start_date).days + 1
            total_price = days * cycle.price_per_day

            with transaction.atomic():
                overlap = Booking.objects.filter(
                    cycle=cycle,
                    status__in=['PENDING', 'CONFIRMED']
                ).filter(
                    Q(start_date__lte=end_date) & Q(end_date__gte=start_date)
                ).exists()

                if overlap:
                    messages.error(request, 'Selected dates are not available. Please choose different dates.')
                    return redirect('cycle_detail', pk=cycle.pk)

                booking = Booking.objects.create(
                    user=request.user,
                    cycle=cycle,
                    start_date=start_date,
                    end_date=end_date,
                    total_price=total_price,
                    status='PENDING'
                )

            return render(request, 'rentals/booking_confirm.html', {'booking': booking})

    else:
        form = BookingForm()

    return render(request, 'rentals/create_booking.html', {'cycle': cycle, 'form': form})


@staff_member_required
def admin_dashboard(request):
    confirmed_bookings = Booking.objects.filter(status='CONFIRMED').order_by('-created_at')
    return render(request, 'rentals/admin_dashboard.html', {'bookings': confirmed_bookings})


@login_required
def start_payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    payment = client.order.create({
        "amount": int(booking.total_price * 100),  # in paise
        "currency": "INR",
        "payment_capture": 1,
    })

    booking.payment_id = payment["id"]
    booking.save()

    return render(request, "rentals/payment_page.html", {
        "booking": booking,
        "payment": payment,
        "razorpay_key": settings.RAZORPAY_KEY_ID,
    })



@csrf_exempt
def payment_success(request):
    if request.method == "POST":
        data = request.POST
        try:
            payment = payment.objects.get(razorpay_order_id=data.get('razorpay_order_id'))
        except payment.DoesNotExist:
            return HttpResponseBadRequest("Invalid order ID")

        params_dict = {
            'razorpay_order_id': data.get('razorpay_order_id'),
            'razorpay_payment_id': data.get('razorpay_payment_id'),
            'razorpay_signature': data.get('razorpay_signature')
        }

        # Verify Razorpay signature
        try:
            client.utility.verify_payment_signature(params_dict)
        except:
            return HttpResponseBadRequest("Signature verification failed")

        # Update payment record
        payment.razorpay_payment_id = data.get('razorpay_payment_id')
        payment.razorpay_signature = data.get('razorpay_signature')
        payment.is_paid = True
        payment.save()

        # Mark booking as confirmed
        booking = payment.booking
        booking.payment_status = "PAID"
        booking.status = 'CONFIRMED'
        booking.save()

        # --- User notifications ---
        subject = "Booking Confirmed ✅"
        email_message = f"""
        Dear {booking.user.username},

        Your booking for {booking.cycle.title} is confirmed!
        Dates: {booking.start_date} to {booking.end_date}
        Total: ₹{booking.total_price}

        Thank you for choosing Cycle Rental 🚲
        """
        send_booking_email(booking.user.email, subject, email_message) # type: ignore

        sms_message = (
        f"Hi {booking.user.username}, your cycle booking is CONFIRMED. "
        f"Cycle: {booking.cycle.title}, Dates: {booking.start_date} - {booking.end_date}. Enjoy your ride! 🚲"
        )
        send_booking_sms(booking.user.profile.phone_number, sms_message) # type: ignore

        # --- Admin notifications ---
        admin_subject = f"New Booking Confirmed: {booking.cycle.title}"
        admin_message = (
            f"A new booking has been confirmed:\n\n"
            f"User: {booking.user.username}\n"
            f"Cycle: {booking.cycle.title}\n"
            f"Dates: {booking.start_date} - {booking.end_date}\n"
            f"Total: ₹{booking.total_price}"
        )
        send_admin_notification(admin_subject, admin_message)

        # Show confirmation page
        return render(request, 'rentals/booking_confirm.html', {'booking': booking})

    return HttpResponseBadRequest("Invalid request")



    



