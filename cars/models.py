from django.db import models
from django.db.models import Avg


class Car(models.Model):
    TRANSMISSION_CHOICES = [
        ("automatic", "Автомат"),
        ("manual", "Механика"),
    ]
    FUEL_CHOICES = [
        ("petrol", "Бензин"),
        ("diesel", "Дизель"),
        ("hybrid", "Гибрид"),
        ("electric", "Электро"),
    ]

    brand = models.CharField("Марка", max_length=50)
    model = models.CharField("Модель", max_length=50)
    year = models.PositiveIntegerField("Год", default=2024)
    price_per_day = models.DecimalField("Цена за день", max_digits=10, decimal_places=2)
    transmission = models.CharField("Коробка", max_length=20, choices=TRANSMISSION_CHOICES, default="automatic")
    fuel = models.CharField("Топливо", max_length=20, choices=FUEL_CHOICES, default="petrol")
    seats = models.PositiveSmallIntegerField("Мест", default=5)
    city = models.CharField("Город", max_length=80, default="Алматы")
    description = models.TextField("Описание", blank=True)
    image = models.ImageField("Основное фото", upload_to="cars/", blank=True, null=True)
    photo_url = models.URLField("Ссылка на фото", max_length=500, blank=True, help_text="Показывается, если основное фото не загружено.")
    available = models.BooleanField("Доступен", default=True)
    created_at = models.DateTimeField("Добавлен", auto_now_add=True)
    updated_at = models.DateTimeField("Изменён", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"

    def __str__(self):
        return f"{self.brand} {self.model}"

    @property
    def rating(self):
        # Если запрос уже посчитал средний рейтинг (annotate), берём его без лишнего запроса.
        if hasattr(self, "avg_rating"):
            average = self.avg_rating
        else:
            average = self.reviews.aggregate(value=Avg("rating"))["value"]
        return round(average, 1) if average else 0

    @property
    def main_image_url(self):
        return self.image.url if self.image else ""


class CarImage(models.Model):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="gallery", verbose_name="Автомобиль")
    image = models.ImageField("Фото", upload_to="cars/gallery/")
    caption = models.CharField("Подпись", max_length=120, blank=True)
    created_at = models.DateTimeField("Добавлено", auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Фотография"
        verbose_name_plural = "Фотографии"

    def __str__(self):
        return f"Фото — {self.car}"
