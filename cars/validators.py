from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, UnidentifiedImageError

MAX_IMAGE_BYTES = 5 * 1024 * 1024
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


def validate_image(file):
    """Проверяет, что загруженный файл — настоящее изображение разумного размера.

    Расширение и заголовок Content-Type клиент может подделать, поэтому смотрим содержимое.
    """
    if file.size > MAX_IMAGE_BYTES:
        raise ValidationError("Файл больше 5 МБ.")
    try:
        image = Image.open(file)
        image_format = image.format
        image.verify()
    except (UnidentifiedImageError, OSError, SyntaxError):
        raise ValidationError("Файл не является изображением.")
    finally:
        file.seek(0)
    if image_format not in ALLOWED_FORMATS:
        raise ValidationError("Допустимы только JPEG, PNG и WEBP.")


def validate_uploaded_image(value):
    # Уже сохранённые файлы (FieldFile) при редактировании не перепроверяем.
    if isinstance(value, UploadedFile):
        validate_image(value)
    return value
