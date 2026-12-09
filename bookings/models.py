from django.conf import settings
from django.db import models
from django.db.models import F, Q
from cars.models import Car


class Booking(models.Model):
    STATUS_CHOICES = [
        ("new", "Новая"),
        ("confirmed", "Подтверждена"),
        ("completed", "Завершена"),
        ("cancelled", "Отменена"),
    ]
    PAYMENT_CHOICES = [
        ("pending", "Ожидает оплаты"),
        ("paid", "Оплачено"),
        ("refunded", "Возвращено"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings", verbose_name="Клиент")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="bookings", verbose_name="Автомобиль")
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания")
    total_price = models.DecimalField("Итого", max_digits=10, decimal_places=2)
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES, default="new")
    payment_status = models.CharField("Оплата", max_length=20, choices=PAYMENT_CHOICES, default="pending")
    customer_note = models.TextField("Комментарий клиента", blank=True)
    admin_note = models.TextField("Комментарий менеджера", blank=True)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Изменено", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
        constraints = [
            models.CheckConstraint(
                condition=Q(end_date__gte=F("start_date")),
                name="booking_end_not_before_start",
            ),
        ]

    def __str__(self):
        return f"#{self.pk} — {self.user.username} — {self.car}"

    @property
    def rental_days(self):
        return max((self.end_date - self.start_date).days, 1)


class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="review")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="car_reviews")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField("Оценка", choices=[(i, str(i)) for i in range(1, 6)])
    text = models.TextField("Отзыв", blank=True, max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
