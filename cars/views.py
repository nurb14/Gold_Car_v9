from datetime import date
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db.models import Avg, Count, Min, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render

from bookings.models import Booking, Review
from bookings.services import busy_car_ids
from car_rental.permissions import staff_required
from .forms import CarForm, CarImageForm
from .models import Car, CarImage


def _catalog():
    return (
        Car.objects.filter(available=True)
        .prefetch_related("gallery")
        .annotate(avg_rating=Avg("reviews__rating"))
    )


def _parse_date(value):
    try:
        return date.fromisoformat(value) if value else None
    except ValueError:
        return None


def home(request):
    cars = _catalog().order_by("price_per_day")[:6]
    stats = Car.objects.filter(available=True).aggregate(count=Count("id"), min_price=Min("price_per_day"))
    avg_rating = Review.objects.aggregate(value=Avg("rating"))["value"]
    return render(request, "home.html", {
        "cars": cars,
        "available_count": stats["count"],
        "min_price": stats["min_price"],
        "avg_rating": round(avg_rating, 1) if avg_rating else None,
    })


def car_list(request):
    cars = _catalog().order_by("price_per_day")
    q = request.GET.get("q", "").strip()
    city = request.GET.get("city", "").strip()
    transmission = request.GET.get("transmission", "").strip()
    fuel = request.GET.get("fuel", "").strip()
    max_price = request.GET.get("max_price", "").strip()
    start_raw = request.GET.get("start_date", "").strip()
    end_raw = request.GET.get("end_date", "").strip()

    if q:
        cars = cars.filter(Q(brand__icontains=q) | Q(model__icontains=q) | Q(city__icontains=q))
    if city:
        cars = cars.filter(city__icontains=city)
    if transmission:
        cars = cars.filter(transmission=transmission)
    if fuel:
        cars = cars.filter(fuel=fuel)
    if max_price:
        try:
            cars = cars.filter(price_per_day__lte=Decimal(max_price))
        except InvalidOperation:
            max_price = ""

    start, end = _parse_date(start_raw), _parse_date(end_raw)
    if start and end and end >= start:
        cars = cars.exclude(id__in=busy_car_ids(start, end))
    else:
        start_raw = end_raw = ""

    return render(request, "car_list.html", {
        "cars": cars, "query": q, "city": city, "transmission": transmission, "fuel": fuel,
        "max_price": max_price, "start_date": start_raw, "end_date": end_raw,
    })


def car_detail(request, pk):
    cars = Car.objects.prefetch_related("gallery", "reviews__user").annotate(avg_rating=Avg("reviews__rating"))
    if not (request.user.is_authenticated and request.user.is_staff):
        cars = cars.filter(available=True)
    car = get_object_or_404(cars, pk=pk)
    return render(request, "car_detail.html", {"car": car})


@staff_required
def dashboard(request):
    from django.contrib.auth.models import User

    revenue = Booking.objects.filter(payment_status="paid").aggregate(total=Sum("total_price"))["total"] or 0
    context = {
        "car_count": Car.objects.count(),
        "available_count": Car.objects.filter(available=True).count(),
        "booking_count": Booking.objects.count(),
        "user_count": User.objects.count(),
        "revenue": revenue,
        "pending_count": Booking.objects.filter(status="new").count(),
        "recent_bookings": Booking.objects.select_related("user", "car").order_by("-created_at")[:8],
    }
    return render(request, "dashboard/dashboard.html", context)


@staff_required
def car_manage(request):
    return render(request, "dashboard/car_manage.html", {"cars": Car.objects.prefetch_related("gallery").order_by("-created_at")})


@staff_required
def car_create(request):
    form = CarForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        car = form.save()
        messages.success(request, f"{car} добавлен в каталог.")
        return redirect("admin_cars")
    return render(request, "dashboard/car_form.html", {"form": form, "title": "Добавить автомобиль", "car": None})


@staff_required
def car_edit(request, pk):
    car = get_object_or_404(Car, pk=pk)
    form = CarForm(request.POST or None, request.FILES or None, instance=car)
    image_form = CarImageForm(request.POST or None, request.FILES or None)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add_image" and image_form.is_valid():
            photo = image_form.save(commit=False)
            photo.car = car
            photo.save()
            messages.success(request, "Фотография добавлена.")
            return redirect("admin_car_edit", pk=car.pk)
        if action == "save" and form.is_valid():
            form.save()
            messages.success(request, "Автомобиль обновлён.")
            return redirect("admin_car_edit", pk=car.pk)
    return render(request, "dashboard/car_form.html", {
        "form": form, "image_form": image_form, "title": "Редактировать автомобиль", "car": car,
    })


@staff_required
def car_delete(request, pk):
    car = get_object_or_404(Car, pk=pk)
    if request.method == "POST":
        name = str(car)
        car.delete()
        messages.success(request, f"{name} удалён.")
    return redirect("admin_cars")


@staff_required
def image_delete(request, pk):
    image = get_object_or_404(CarImage, pk=pk)
    car_id = image.car_id
    if request.method == "POST":
        image.delete()
        messages.success(request, "Фотография удалена.")
    return redirect("admin_car_edit", pk=car_id)
