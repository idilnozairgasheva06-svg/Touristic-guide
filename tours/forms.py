from datetime import date

from django import forms

from accounts.models import CITY_CHOICES

from .models import Category, Review, Tour


class TourForm(forms.ModelForm):
    class Meta:
        model = Tour
        # No "guide" here: the view sets it
        fields = ['title', 'description', 'category', 'city', 'start_date', 'days', 'price', 'seats', 'photo']
        labels = {
            'start_date': 'Start date',
            'days': 'How many days',
            'price': 'Price for one person, €',
            'seats': 'Number of seats',
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Sunset walk in Trastevere'}),
            'description': forms.Textarea(attrs={'rows': 6}),
            # <input type="date"> understands only the format 2027-05-31.
            # Without "format" the old date is not shown on the edit page
            'start_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 5:
            raise forms.ValidationError('The title must have at least 5 characters.')
        return title

    def clean_price(self):
        price = self.cleaned_data['price']
        if price <= 0:
            raise forms.ValidationError('The price must be more than 0.')
        return price

    def clean_start_date(self):
        start_date = self.cleaned_data['start_date']
        # The guide can still fix the text of an old tour if the date stays the same
        date_changed = start_date != self.instance.start_date
        if start_date < date.today() and date_changed:
            raise forms.ValidationError('The date can\'t be in the past.')
        return start_date

    def clean_days(self):
        days = self.cleaned_data['days']
        if days < 1 or days > 30:
            raise forms.ValidationError('A tour can be from 1 to 30 days.')
        return days

    def clean_seats(self):
        seats = self.cleaned_data['seats']
        if seats < 1 or seats > 100:
            raise forms.ValidationError('A tour can have from 1 to 100 seats.')
        # self.instance.pk exists only on update. A new tour has no bookings yet
        if self.instance.pk and seats < self.instance.booked_seats():
            raise forms.ValidationError(f'{self.instance.booked_seats()} seats are already booked.')
        return seats


class ReviewForm(forms.ModelForm):
    # I write this field again to show stars in the select, not the numbers 1-5
    rating = forms.TypedChoiceField(
        choices=[(5, '★★★★★'), (4, '★★★★☆'), (3, '★★★☆☆'), (2, '★★☆☆☆'), (1, '★☆☆☆☆')],
        coerce=int,  # the browser sends the text "5", I need the number 5
    )

    class Meta:
        model = Review
        fields = ['rating', 'text']
        labels = {'text': 'Your review'}
        widgets = {
            'text': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_text(self):
        text = self.cleaned_data['text']
        if len(text) < 10:
            raise forms.ValidationError('Write at least 10 characters.')
        return text


class TourFilterForm(forms.Form):
    """
    The filters on the page "All tours". It is a GET form.
    Two reasons to use a form here:
    1. it checks the data: price_min=abc doesn't break the site
    2. it keeps the values after the page reloads
    """
    SORT_CHOICES = [
        ('start_date', 'Soonest'),
        ('price', 'Cheapest'),
        ('-price', 'Most expensive'),
        ('-views', 'Most viewed'),
    ]

    q = forms.CharField(label='Search', required=False, widget=forms.TextInput(attrs={'placeholder': 'Tour title'}))
    category = forms.ModelChoiceField(Category.objects.all(), required=False, empty_label='All categories')
    city = forms.ChoiceField(choices=[('', 'All cities')] + CITY_CHOICES, required=False)
    price_min = forms.IntegerField(label='Price from, €', required=False, min_value=0)
    price_max = forms.IntegerField(label='Price to, €', required=False, min_value=0)
    max_days = forms.IntegerField(label='Max days', required=False, min_value=1)
    date_from = forms.DateField(label='From date', required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    sort = forms.ChoiceField(label='Sort by', choices=SORT_CHOICES, required=False)
