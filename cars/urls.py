from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("catalog/", views.car_list, name="car_list"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("<int:pk>/", views.car_detail, name="car_detail"),
    path("manage/", views.car_manage, name="admin_cars"),
    path("manage/add/", views.car_create, name="admin_car_create"),
    path("manage/<int:pk>/edit/", views.car_edit, name="admin_car_edit"),
    path("manage/<int:pk>/delete/", views.car_delete, name="admin_car_delete"),
    path("manage/photo/<int:pk>/delete/", views.image_delete, name="admin_image_delete"),
]
