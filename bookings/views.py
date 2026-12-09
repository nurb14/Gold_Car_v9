from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from car_rental.permissions import staff_required
from cars.models import Car
from .forms import BookingForm, ReviewForm
from .models import Booking, Review
from .services import overlapping_bookings, rental_days


@login_required
def booking_create(request, car_id):
    car = get_object_or_404(Car, pk=car_id, available=True)
    form = BookingForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        start = form.cleaned_data["start_date"]
        end = form.cleaned_data["end_date"]
        with transaction.atomic():
            # Блокируем строку автомобиля: две одновременные заявки не смогут пройти проверку занятости одна за другой.
            locked = Car.objects.select_for_update().get(pk=car.pk)
            if not locked.available:
                form.add_error(None, "Автомобиль сейчас недоступен.")
            elif overlapping_bookings(start, end).filter(car=locked).exists():
                form.add_error(None, "Автомобиль уже занят на выбранные даты.")
            else:
                booking = form.save(commit=False)
                booking.user = request.user
                booking.car = locked
                booking.total_price = locked.price_per_day * rental_days(start, end)
                booking.save()
                messages.success(request, f"Бронирование #{booking.pk} создано. Сумма: {booking.total_price:,.0f} ₸".replace(",", " "))
                return redirect("booking_list")
    return render(request, "booking_form.html", {"form": form, "car": car, "today": timezone.localdate().isoformat()})


@login_required
def booking_list(request):
    bookings = Booking.objects.filter(user=request.user).select_related("car").prefetch_related("review")
    return render(request, "booking_list.html", {"bookings": bookings, "today": timezone.localdate()})


@login_required
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if request.method == "POST" and booking.status in ["new", "confirmed"] and booking.start_date > timezone.localdate():
        booking.status = "cancelled"
        booking.save(update_fields=["status", "updated_at"])
        messages.success(request, f"Бронирование #{booking.pk} отменено.")
    return redirect("booking_list")


@login_required
def review_create(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user, status="completed")
    if hasattr(booking, "review"):
        messages.info(request, "Отзыв для этого заказа уже оставлен.")
        return redirect("booking_list")
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        review = form.save(commit=False)
        review.booking = booking
        review.user = request.user
        review.car = booking.car
        review.save()
        messages.success(request, "Спасибо за отзыв!")
        return redirect("booking_list")
    return render(request, "review_form.html", {"form": form, "booking": booking})


@staff_required
def admin_bookings(request):
    bookings = Booking.objects.select_related("user", "car")
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()
    if status in dict(Booking.STATUS_CHOICES):
        bookings = bookings.filter(status=status)
    if q:
        bookings = bookings.filter(
            Q(user__username__icontains=q)
            | Q(user__email__icontains=q)
            | Q(car__brand__icontains=q)
            | Q(car__model__icontains=q)
        )
    return render(request, "dashboard/bookings.html", {
        "bookings": bookings, "status": status, "statuses": Booking.STATUS_CHOICES, "q": q,
    })


@staff_required
def booking_status(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == "POST":
        status = request.POST.get("status")
        payment = request.POST.get("payment_status")
        if status in dict(Booking.STATUS_CHOICES):
            booking.status = status
        if payment in dict(Booking.PAYMENT_CHOICES):
            booking.payment_status = payment
        booking.save()
        messages.success(request, f"Заказ #{booking.pk} обновлён.")
    return redirect("admin_bookings")
