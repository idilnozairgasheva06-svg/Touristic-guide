import secrets

from django.core.mail import send_mail

from .models import EmailCode


def send_email(to, subject, text):
    try:
        send_mail(subject, text, None, [to])
        return True
    except Exception as error:
        print('Email was not sent:', error)
        return False


def send_code(user, subject):
    user.codes.all().delete()
    code = str(secrets.randbelow(900000) + 100000)
    EmailCode.objects.create(user=user, code=code)

    return send_email(user.email, subject, f'Hi {user.username}! Your code is {code}. It works for 10 minutes.')


def is_code_right(user, code):
    """True if this user has this code and it is not older than 10 minutes."""
    email_code = user.codes.filter(code=code).first()
    return email_code is not None and not email_code.is_expired()
