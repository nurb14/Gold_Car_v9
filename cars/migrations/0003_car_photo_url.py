from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("cars", "0002_car_extended"),
    ]

    operations = [
        migrations.AddField(
            model_name="car",
            name="photo_url",
            field=models.URLField(blank=True, help_text="Показывается, если основное фото не загружено.", max_length=500, verbose_name="Ссылка на фото"),
        ),
    ]
