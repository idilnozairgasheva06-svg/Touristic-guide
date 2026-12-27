"""
Changes the drawn demo pictures to real photos from Wikipedia:   python manage.py load_photos
Run it after seed_demo. It needs the internet.
"""
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from tours import demo_data
from tours.models import Tour

# Wikipedia asks every program to say its name
HEADERS = {'User-Agent': 'TourGo-student-project/1.0'}


def download(url):
    with urlopen(Request(url, headers=HEADERS), timeout=30) as response:
        return response.read()


class Command(BaseCommand):
    help = 'Download real photos for the demo tours'

    def handle(self, *args, **options):
        for row in demo_data.TOURS:
            picture, wiki_page, title = row[0], row[1], row[2]
            tour = Tour.objects.filter(title=title).first()
            if tour is None:
                continue

            # Ask Wikipedia for the main photo of the page, about 1280 pixels wide
            params = urlencode({
                'action': 'query', 'prop': 'pageimages', 'titles': wiki_page,
                'pithumbsize': 1280, 'redirects': 1, 'format': 'json',
            })
            try:
                answer = json.loads(download('https://en.wikipedia.org/w/api.php?' + params))
                page = list(answer['query']['pages'].values())[0]
                photo_url = page['thumbnail']['source']
                tour.photo.save(f'{picture}_photo.jpg', ContentFile(download(photo_url)))
                print('OK   ', title, '-', photo_url)
            except Exception as error:
                # No photo or no internet: the old picture stays
                print('SKIP ', title, '-', error)
            time.sleep(1)  # be polite to the server
