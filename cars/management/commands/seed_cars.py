from django.core.management.base import BaseCommand

from cars.models import Car

# Фото подобраны по названию модели. Для пустой строки фото нет, карточка покажет заглушку.
DEMO_CARS = [
    ("Toyota", "Camry", 18000, "https://images.pexels.com/photos/28688908/pexels-photo-28688908.jpeg?auto=compress&cs=tinysrgb&w=1200"),
    ("Hyundai", "Elantra", 14500, "https://images.pexels.com/photos/32911906/pexels-photo-32911906.jpeg?auto=compress&cs=tinysrgb&w=1200"),
    ("Kia", "Cerato", 15500, ""),
    ("Chevrolet", "Cobalt", 13500, ""),
    ("Changan", "CS55 Plus", 21000, ""),
    ("Hyundai", "Tucson", 22000, "https://images.pexels.com/photos/19911371/pexels-photo-19911371.jpeg?auto=compress&cs=tinysrgb&w=1200"),
]

# Демо-фото предыдущих версий. Только они заменяются, ссылки, добавленные администратором, не трогаются.
OLD_DEMO_PHOTOS = {"https://images.pexels.com/photos/34404245/pexels-photo-34404245.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/34404249/pexels-photo-34404249.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/34404248/pexels-photo-34404248.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/14649123/pexels-photo-14649123.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/1519192/pexels-photo-1519192.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/17792318/pexels-photo-17792318.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/16288341/pexels-photo-16288341.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/7744715/pexels-photo-7744715.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/9827750/pexels-photo-9827750.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/23157986/pexels-photo-23157986.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/10994365/pexels-photo-10994365.jpeg?auto=compress&cs=tinysrgb&w=1200", "https://images.pexels.com/photos/32911906/pexels-photo-32911906.jpeg?auto=compress&cs=tinysrgb&w=1200"}


class Command(BaseCommand):
    help = "Добавляет демонстрационные автомобили и фото из открытых источников (Pexels)."

    def handle(self, *args, **options):
        created = photos_updated = 0
        for brand, model, price, photo in DEMO_CARS:
            car, was_created = Car.objects.get_or_create(
                brand=brand,
                model=model,
                defaults={"price_per_day": price, "available": True, "photo_url": photo},
            )
            if was_created:
                created += 1
            elif not car.image and car.photo_url != photo and (not car.photo_url or car.photo_url in OLD_DEMO_PHOTOS):
                car.photo_url = photo
                car.save(update_fields=["photo_url"])
                photos_updated += 1
        self.stdout.write(self.style.SUCCESS(f"Готово. Добавлено автомобилей: {created}, обновлено фото: {photos_updated}"))
