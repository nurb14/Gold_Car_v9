from django.contrib import admin
from .models import Car, CarImage


class CarImageInline(admin.TabularInline):
    model = CarImage
    extra = 1


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("brand", "model", "year", "price_per_day", "city", "available")
    list_filter = ("available", "brand", "city", "transmission", "fuel")
    search_fields = ("brand", "model", "city")
    inlines = [CarImageInline]


@admin.register(CarImage)
class CarImageAdmin(admin.ModelAdmin):
    list_display = ("car", "caption", "created_at")
    search_fields = ("car__brand", "car__model")
