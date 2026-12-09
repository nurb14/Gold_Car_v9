from django.urls import path

from . import views

urlpatterns = [
    path("", views.booking_list, name="booking_list"),
    path("new/<int:car_id>/", views.booking_create, name="booking_create"),
    path("<int:pk>/cancel/", views.booking_cancel, name="booking_cancel"),
    path("<int:pk>/review/", views.review_create, name="review_create"),
    path("manage/", views.admin_bookings, name="admin_bookings"),
    path("manage/<int:pk>/status/", views.booking_status, name="admin_booking_status"),
]
