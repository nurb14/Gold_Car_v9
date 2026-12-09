from django.db import migrations, models
from django.db.models import F, Q


class Migration(migrations.Migration):

    dependencies = [
        ("bookings", "0003_commercial_v4"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="booking",
            constraint=models.CheckConstraint(
                condition=Q(end_date__gte=F("start_date")),
                name="booking_end_not_before_start",
            ),
        ),
    ]
