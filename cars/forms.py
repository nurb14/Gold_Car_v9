from django import forms

from .models import Car, CarImage
from .validators import validate_uploaded_image


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = [
            "brand", "model", "year", "price_per_day", "transmission",
            "fuel", "seats", "city", "description", "image", "photo_url", "available",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "Описание автомобиля..."}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
            "photo_url": forms.URLInput(attrs={"placeholder": "https://…"}),
            "year": forms.NumberInput(attrs={"min": 1990, "max": 2100}),
            "seats": forms.NumberInput(attrs={"min": 1, "max": 20}),
            "price_per_day": forms.NumberInput(attrs={"min": 0, "step": "100"}),
        }

    def clean_image(self):
        return validate_uploaded_image(self.cleaned_data.get("image"))


class CarImageForm(forms.ModelForm):
    class Meta:
        model = CarImage
        fields = ["image", "caption"]
        widgets = {
            "image": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        }

    def clean_image(self):
        return validate_uploaded_image(self.cleaned_data.get("image"))
