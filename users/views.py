from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from car_rental.permissions import staff_required

User = get_user_model()


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Аккаунт создан.")
        return redirect("car_list")
    return render(request, "register.html", {"form": form})


def user_logout(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "Вы вышли из аккаунта.")
    return redirect("home")


@login_required
def profile(request):
    return render(request, "profile.html")


@staff_required
def admin_users(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    users = User.objects.annotate(bookings_count=Count("bookings", distinct=True)).order_by("-date_joined")
    if query:
        users = users.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
            | Q(first_name__icontains=query) | Q(last_name__icontains=query)
        )
    if status == "active":
        users = users.filter(is_active=True)
    elif status == "inactive":
        users = users.filter(is_active=False)
    return render(request, "dashboard/users.html", {
        "users": users, "q": query, "status": status, "total_users": User.objects.count(),
    })
