from django.contrib.auth.backends import ModelBackend

from .models import User


def find_user(login):
    """Find a user by username or by email. Returns None if there is no such user."""
    user = User.objects.filter(username=login).first()
    if user is None:
        # iexact = big and small letters are the same: Ali@Gmail.com = ali@gmail.com
        user = User.objects.filter(email__iexact=login).first()
    return user


class EmailOrUsernameBackend(ModelBackend):
    # authenticate() in the login view calls this method.
    # "username" here is the text from the field "Email or username"
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None

        user = find_user(username)

        # user_can_authenticate checks is_active: a user without a confirmed email can't log in
        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
