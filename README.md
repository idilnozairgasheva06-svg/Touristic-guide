# TourGo

A Django site where local guides offer tours in Italy and travelers book seats.

## Start the project

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
python manage.py migrate
python manage.py seed_demo       # demo tours, users, bookings, reviews
python manage.py createsuperuser # for /admin/
python manage.py runserver
```

Open http://127.0.0.1:8000

Demo users: guides `giulia`, `marco`, `chiara`, `nino`; travelers `daniel`, `aziz`, `malika`.
The password for all of them is `ciao-italia-27`.

**Real photos.** The demo pictures are drawings. `python manage.py load_photos` changes them to
photos from Wikipedia. Their authors and licenses are on the Wikipedia page of each photo.

**Emails.** If `.env` has no Gmail address, the code is printed in the terminal.
For real emails write your Gmail and a Gmail **App Password** in `.env`.

## Where is what

| Folder | What is inside |
|---|---|
| `server/` | settings and main urls |
| `accounts/` | User, EmailCode, register, login, password reset, profile, guide page |
| `tours/` | Category, Tour, Favorite, Review, all tour pages, statistics |
| `bookings/` | Booking, my bookings, bookings for my tours |
| `templates/` | HTML. Files with `_` at the start are small parts for `{% include %}` |
| `static/` | CSS, fonts, pictures of the design |
| `demo_photos/` | pictures for `seed_demo` |

## Key ideas

**1. How a page works.** `urls.py` finds the view, the view takes data from the models,
and the template shows it.

**2. Custom User.** `User` extends `AbstractUser`, so username, password and login already work.
I only added new fields. `AUTH_USER_MODEL` must be in the settings before the first `migrate`.

**3. Register with a code.** The new user has `is_active=False` and can't log in.
`send_code()` saves 6 digits in `EmailCode` and sends them. The right code sets `is_active=True`.
"Forgot password" uses the same function.

**4. Login with email or username.** `authenticate()` asks the backend from `settings.py`.
My backend looks for the username first and then for the email (`iexact` = any letter case).

**5. `commit=False`.** `form.save(commit=False)` makes the object but doesn't save it.
So the view can add the guide: `tour.guide = request.user`. The user can't choose another guide.

**6. Only the owner can edit.** `get_object_or_404(Tour, pk=pk, guide=request.user)`:
if the tour is not mine, the page is 404.

**7. Seats.** `seats_left()` = all seats minus the people in bookings that are not cancelled.
Waiting bookings count too. The view checks it before saving.

**8. Hiding a button is not protection.** A user can send a POST without the button.
So the template hides the form, and the view checks the same rules again.

**9. `aggregate` and `annotate`.** `aggregate` gives one answer for the whole list (average price of all tours).
`annotate` gives every object its own number (tours in each category).

**10. N+1.** 12 cards with `{{ tour.category.name }}` = 12 more queries.
`select_related('category')` takes everything in one query.

**11. GET and POST.** GET only shows. POST changes something and needs `{% csrf_token %}`.
Search is GET, so the filters are in the address and you can share the link.

**12. Errors on the tour page.** Booking and review forms live on the tour page but have their own views.
If a form is wrong, the view shows the tour page again with that form. `get_tour_context()` collects the data for it.

## Bonus features

- Pages in the tour list (12 tours per page), the filters still work on page 2
- Emails to the guide about a new booking and to the traveler about a new status
- The email code works for 10 minutes and only one time
- Messages after actions
- Demo data with one command

## Fonts

Caprasimo (headings) and Onest (text). Both are free, the licenses are in `static/fonts/`.
