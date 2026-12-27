from django import forms

from accounts.forms import check_phone

from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['people', 'phone']
        labels = {'people': 'How many people', 'phone': 'Your phone'}
        widgets = {
            'people': forms.NumberInput(attrs={'min': 1}),
            'phone': forms.TextInput(attrs={'placeholder': '+998901234567'}),
        }

    def clean_people(self):
        people = self.cleaned_data['people']
        if people < 1:
            raise forms.ValidationError('Book at least 1 seat.')
        return people

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        check_phone(phone)
        return phone
