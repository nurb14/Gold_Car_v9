from django.db import migrations, models
import django.db.models.deletion
from django.utils import timezone


class Migration(migrations.Migration):
    dependencies = [
        ("cars", "0001_initial"),
    ]

    operations = [
        migrations.AddField(model_name="car", name="year", field=models.PositiveIntegerField(default=2024, verbose_name="Год")),
        migrations.AddField(model_name="car", name="transmission", field=models.CharField(choices=[("automatic", "Автомат"), ("manual", "Механика")], default="automatic", max_length=20, verbose_name="Коробка")),
        migrations.AddField(model_name="car", name="fuel", field=models.CharField(choices=[("petrol", "Бензин"), ("diesel", "Дизель"), ("hybrid", "Гибрид"), ("electric", "Электро")], default="petrol", max_length=20, verbose_name="Топливо")),
        migrations.AddField(model_name="car", name="seats", field=models.PositiveSmallIntegerField(default=5, verbose_name="Мест")),
        migrations.AddField(model_name="car", name="city", field=models.CharField(default="Алматы", max_length=80, verbose_name="Город")),
        migrations.AddField(model_name="car", name="description", field=models.TextField(blank=True, verbose_name="Описание")),
        migrations.AddField(model_name="car", name="image", field=models.ImageField(blank=True, null=True, upload_to="cars/", verbose_name="Основное фото")),
        migrations.AddField(model_name="car", name="created_at", field=models.DateTimeField(auto_now_add=True, default=timezone.now, verbose_name="Добавлен")),
        migrations.AddField(model_name="car", name="updated_at", field=models.DateTimeField(auto_now=True, default=timezone.now, verbose_name="Изменён")),
        migrations.CreateModel(
            name="CarImage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image", models.ImageField(upload_to="cars/gallery/", verbose_name="Фото")),
                ("caption", models.CharField(blank=True, max_length=120, verbose_name="Подпись")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Добавлено")),
                ("car", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="gallery", to="cars.car", verbose_name="Автомобиль")),
            ],
            options={"ordering": ["created_at"], "verbose_name": "Фотография", "verbose_name_plural": "Фотографии"},
        ),
    ]
