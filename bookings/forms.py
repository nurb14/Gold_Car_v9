from django import forms
from django.utils import timezone
from .models import Booking, Review

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['start_date','end_date','customer_note']
        widgets = {
            'start_date': forms.DateInput(attrs={'type':'date'}),
            'end_date': forms.DateInput(attrs={'type':'date'}),
            'customer_note': forms.Textarea(attrs={'rows':3,'placeholder':'Дополнительные пожелания (необязательно)'})
        }
    def clean(self):
        data = super().clean(); start=data.get('start_date'); end=data.get('end_date')
        if start and start < timezone.localdate(): self.add_error('start_date','Дата начала не может быть в прошлом.')
        if start and end and end < start: self.add_error('end_date','Дата окончания должна быть не раньше даты начала.')
        return data

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating','text']
        widgets = {'text': forms.Textarea(attrs={'rows':4,'placeholder':'Расскажите о вашем опыте аренды...'})}
