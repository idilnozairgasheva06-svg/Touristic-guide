from django import forms
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.core.exceptions import ValidationError

from .models import User


def check_phone(phone):
    """The same phone rule for the profile and for bookings."""
    if not phone.startswith('+998') or len(phone) != 13 or not phone[1:].isdigit():
        raise ValidationError('The phone must look like +998901234567.')


class RegisterForm(forms.Form):
    username = forms.CharField(max_length=150, validators=[UnicodeUsernameValidator()])
    email = forms.EmailField(max_length=254)
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Password again', widget=forms.PasswordInput)

    # Django calls clean_<field> by itself when I write form.is_valid()
    def clean_username(self):
        username = self.cleaned_data['username']
        # No @, so a username can't look like the email of another person
        if '@' in username:
            raise ValidationError('A username can\'t have the @ sign.')
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('This username is taken.')
        return username

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('This email is taken.')
        return email

    # clean() runs after all clean_<field>. Here I can compare two fields
    def clean(self):
        data = super().clean()
        password1 = data.get('password1')
        password2 = data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'The passwords are different.')

        if password1:
            # This user is not saved. Django needs it to check
            # that the password is not similar to the username or email
            user = User(username=data.get('username', ''), email=data.get('email', ''))
            try:
                validate_password(password1, user)
            except ValidationError as error:
                self.add_error('password1', error)
        return data


class CodeForm(forms.Form):
    code = forms.CharField(
        label='Code from the email',
        max_length=6,
        widget=forms.TextInput(attrs={'inputmode': 'numeric', 'autocomplete': 'one-time-code'}),
    )


class LoginForm(forms.Form):
    login = forms.CharField(label='Email or username')
    password = forms.CharField(widget=forms.PasswordInput)


class PasswordResetForm(forms.Form):
    email = forms.EmailField(label='Your email')


class NewPasswordForm(forms.Form):
    code = forms.CharField(
        label='Code from the email',
        max_length=6,
        widget=forms.TextInput(attrs={'inputmode': 'numeric', 'autocomplete': 'one-time-code'}),
    )
    password1 = forms.CharField(label='New password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='New password again', widget=forms.PasswordInput)

    # The view gives me the user: NewPasswordForm(request.POST, user=user)
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_password1(self):
        password = self.cleaned_data['password1']
        validate_password(password, self.user)
        return password

    def clean(self):
        data = super().clean()
        password1 = data.get('password1')
        password2 = data.get('password2')
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'The passwords are different.')
        return data


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'city', 'avatar', 'bio']
        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': '+998901234567'}),
            'bio': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        # The phone can be empty
        if phone:
            check_phone(phone)
        return phone
