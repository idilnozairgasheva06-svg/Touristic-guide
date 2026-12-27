"""
Data for the demo site. The command "seed_demo" uses it.

One tour = (picture file, Wikipedia page, title, category, city, guide,
            start in N days, days, price, seats, views, description)
A minus in "start in N days" means that the tour is in the past.
"""

CATEGORIES = ['History', 'Art', 'Food and wine', 'Sea', 'Lakes', 'Mountains', 'City walks']

# (username, first name, last name, city, phone, bio)
GUIDES = [
    ('giulia', 'Giulia', 'Ferri', 'rome', '+998901112233',
     'I studied archaeology in Rome and I still find something new in the Forum every month. My groups are small and we always stop for coffee.'),
    ('marco', 'Marco', 'Bellini', 'venice', '+998902223344',
     'I grew up on the lagoon and learned to row before I learned to ride a bike. I show the quiet side of Venice and the north.'),
    ('chiara', 'Chiara', 'Conti', 'florence', '+998903334455',
     'Art teacher from Florence. I love old frescoes, new restaurants and long walks between vineyards.'),
    ('nino', 'Nino', 'Russo', 'naples', '+998904445566',
     'Sea, volcanoes and street food. If you like to walk and eat, we will be friends.'),
]
TRAVELERS = [
    ('daniel', 'Daniel', 'Klein', 'milan', '+998935556677', 'I travel with a small backpack and a big camera.'),
    ('aziz', 'Aziz', 'Karimov', 'other', '+998946667788', 'First time in Italy. I want to see everything!'),
    ('malika', 'Malika', 'Yusupova', 'other', '+998977778899', 'I plan every trip around the food.'),
]

TOURS = [
    ('colosseum', 'Colosseum', 'Colosseum before the crowds', 'History', 'rome', 'giulia', 6, 1, 65, 12, 340,
     'We enter the Colosseum with the first group of the day, when the stones are still cold and the arena is quiet.\n\nThen we walk up to the Palatine Hill for the best view of the Forum.'),
    ('trevi', 'Trevi Fountain', 'Fountains and squares of Rome', 'City walks', 'rome', 'giulia', 14, 1, 35, 15, 210,
     'An evening walk from Piazza Navona to the Trevi Fountain. We talk about the sculptors who hated each other and stop for a real gelato.'),
    ('trastevere', 'Trastevere', 'Trastevere food evening', 'Food and wine', 'rome', 'giulia', 22, 1, 80, 8, 265,
     'Five small places, five dishes: suppli, carbonara, artichokes, pizza by the slice and tiramisu. Come hungry.'),
    ('forum', 'Roman Forum', 'Ancient Rome in three days', 'History', 'rome', 'giulia', 40, 3, 290, 10, 175,
     'Day 1: the Forum and the Palatine. Day 2: the Appian Way and the catacombs. Day 3: the old port of Ostia Antica.'),
    ('duomo_florence', 'Florence Cathedral', 'Under the dome of Florence', 'Art', 'florence', 'chiara', 9, 2, 180, 12, 300,
     'We climb 463 steps between the two walls of the dome and look at Florence from the top. On the second day we visit the workshops where the stone is still cut by hand.'),
    ('ponte_vecchio', 'Ponte Vecchio', 'Goldsmiths of Ponte Vecchio', 'City walks', 'florence', 'chiara', 17, 1, 40, 14, 120,
     'A slow walk along the Arno. We cross the old bridge, visit a goldsmith family and finish at sunset on Piazzale Michelangelo.'),
    ('chianti', 'Chianti', 'Chianti wine weekend', 'Food and wine', 'florence', 'chiara', 28, 2, 240, 8, 410,
     'Two days between the hills of Tuscany. Three small wineries, one long lunch under the trees and a night in a farmhouse.'),
    ('grand_canal', 'Grand Canal (Venice)', 'Row your own boat in Venice', 'City walks', 'venice', 'marco', 5, 1, 70, 6, 380,
     'You will learn to row standing up, like the Venetians do. We start in a quiet canal and end near the Grand Canal.'),
    ('burano', 'Burano', 'Burano, Murano and the lagoon', 'Art', 'venice', 'marco', 19, 1, 55, 16, 230,
     'Glass masters on Murano, lace and colored houses on Burano, and fried fish on a small island without cars.'),
    ('venice_night', 'Venice', 'Venice after dark', 'City walks', 'venice', 'marco', 33, 1, 45, 12, 150,
     'When the day visitors leave, the city is ours. We walk through empty squares and listen to old ghost stories.'),
    ('duomo_milan', 'Milan Cathedral', 'On the roof of Milan Cathedral', 'Art', 'milan', 'marco', 12, 1, 50, 20, 190,
     'We walk between hundreds of marble statues on the roof. On a clear day you can see the Alps.'),
    ('como', 'Lake Como', 'Villas of Lake Como', 'Lakes', 'milan', 'marco', 24, 2, 260, 10, 280,
     'By train from Milan and then by boat from village to village: Varenna, Bellagio and a garden with 500-year-old trees.'),
    ('navigli', 'Navigli', 'Navigli canals and aperitivo', 'Food and wine', 'milan', 'marco', 30, 1, 48, 10, 95,
     'The evening ritual of Milan: a drink, small plates and a walk along the old canals that Leonardo helped to design.'),
    ('vesuvius', 'Mount Vesuvius', 'Up to the crater of Vesuvius', 'Mountains', 'naples', 'nino', 8, 1, 60, 14, 360,
     'An easy walk to the crater, a view over the whole bay and pizza in the town below. Bring good shoes and a jacket.'),
    ('amalfi', 'Amalfi Coast', 'Amalfi Coast on foot', 'Sea', 'naples', 'nino', 35, 4, 420, 10, 450,
     'Four days on the Path of the Gods and the old stairs between villages. We swim every afternoon.'),
    ('capri', 'Capri', 'Around Capri by boat', 'Sea', 'naples', 'nino', 45, 1, 95, 8, 320,
     'A wooden boat, green and white caves and a swim under the famous rocks. Lunch is on board.'),
    ('mole', 'Mole Antonelliana', 'Turin: chocolate and cinema', 'Food and wine', 'turin', 'marco', 26, 2, 150, 12, 85,
     'Old cafes, hot chocolate with coffee and the cinema museum inside the tower. A calm weekend in an elegant city.'),
    ('langhe', 'Langhe', 'Truffle hunt in Langhe', 'Food and wine', 'turin', 'chiara', 50, 2, 310, 6, 205,
     'We walk in the forest with a truffle hunter and his dog. What we find, we eat with fresh pasta.'),
    ('two_towers', 'Two Towers, Bologna', 'Towers and arcades of Bologna', 'History', 'bologna', 'chiara', 11, 1, 38, 18, 110,
     'Bologna once had around a hundred towers. We look for the ones that are left and walk under the longest arcade in the world.'),
    ('bologna_food', 'Bologna', 'Make tagliatelle in Bologna', 'Food and wine', 'bologna', 'chiara', 21, 1, 75, 8, 240,
     'A cooking class in a home kitchen. You will make fresh pasta, a slow ragu and then eat everything.'),
    ('verona', 'Castelvecchio Bridge', 'Verona without Juliet', 'History', 'verona', 'marco', 16, 1, 42, 15, 130,
     'Everybody goes to the balcony. We go to the Roman theater, the red castle bridge and a wine bar from 1890.'),
    ('garda', 'Lake Garda', 'Lake Garda by bike', 'Lakes', 'verona', 'marco', 38, 3, 275, 10, 185,
     'Three easy days on the bike path above the water. Lemon gardens, castles and a swim at the end of every day.'),
    ('pisa', 'Leaning Tower of Pisa', 'Pisa in one morning', 'History', 'pisa', 'chiara', 13, 1, 30, 20, 255,
     'Yes, we take the photo with the tower. Then I show you the Pisa that most people miss: the river, the market and the student cafes.'),
    ('mondello', 'Mondello', 'Palermo beach days', 'Sea', 'palermo', 'nino', 42, 3, 230, 12, 170,
     'White sand, Arab and Norman churches in the morning and the sea in the afternoon.'),
    # the tours below are in the past
    ('palermo_market', 'Ballarò', 'Street markets of Palermo', 'Food and wine', 'palermo', 'nino', -20, 1, 45, 10, 390,
     'We eat our way through the Ballaro market: chickpea fritters, sea urchins and cannoli that are filled in front of you.'),
    ('dolomites', 'Dolomites', 'First snow in the Dolomites', 'Mountains', 'other', 'marco', -35, 5, 490, 8, 430,
     'Five days from hut to hut. We walk 4-5 hours a day and sleep above the clouds.'),
    ('cinque_terre', 'Cinque Terre', 'Five villages of Cinque Terre', 'Sea', 'other', 'chiara', -50, 3, 270, 12, 405,
     'Five villages, one path above the sea and a lot of pesto. We take the train when the legs are tired.'),
    ('lucca', 'Lucca', 'Lucca on the old walls', 'City walks', 'pisa', 'chiara', -12, 1, 35, 14, 90,
     'We rent bikes and ride around the city on top of its walls. Then we climb the tower with trees on the roof.'),
]

# These tours are closed by the guide
CLOSED = ['navigli', 'capri', 'lucca']

# (picture file of the tour, traveler, people, status)
# "colosseum" and "grand_canal" are FULL after these bookings
BOOKINGS = [
    ('colosseum', 'daniel', 5, 'confirmed'),
    ('colosseum', 'aziz', 4, 'confirmed'),
    ('colosseum', 'malika', 3, 'pending'),
    ('grand_canal', 'aziz', 2, 'confirmed'),
    ('grand_canal', 'malika', 4, 'confirmed'),
    ('palermo_market', 'daniel', 2, 'confirmed'),
    ('palermo_market', 'aziz', 1, 'confirmed'),
    ('palermo_market', 'malika', 3, 'confirmed'),
    ('dolomites', 'daniel', 1, 'confirmed'),
    ('dolomites', 'aziz', 2, 'confirmed'),
    ('dolomites', 'malika', 2, 'cancelled'),
    ('cinque_terre', 'daniel', 2, 'confirmed'),
    ('cinque_terre', 'malika', 2, 'confirmed'),
    ('lucca', 'aziz', 3, 'confirmed'),
    ('lucca', 'malika', 1, 'confirmed'),
    ('chianti', 'daniel', 2, 'pending'),
    ('chianti', 'malika', 2, 'pending'),
    ('vesuvius', 'aziz', 3, 'pending'),
    ('vesuvius', 'daniel', 1, 'cancelled'),
    ('amalfi', 'malika', 2, 'confirmed'),
    ('como', 'daniel', 2, 'pending'),
    ('forum', 'aziz', 2, 'pending'),
    ('burano', 'malika', 1, 'cancelled'),
    ('duomo_florence', 'aziz', 2, 'confirmed'),
]

# (picture file of the tour, traveler, rating, text). Only for confirmed bookings
REVIEWS = [
    ('palermo_market', 'daniel', 5, 'Nino knows every seller by name. I would never find these places alone.'),
    ('palermo_market', 'aziz', 4, 'Very tasty and very loud. Come without breakfast!'),
    ('palermo_market', 'malika', 5, 'The cannoli at the end were the best thing I ate this year.'),
    ('dolomites', 'daniel', 5, 'Hard days, warm huts and incredible views. Marco was calm even in the snow.'),
    ('dolomites', 'aziz', 4, 'Beautiful, but the third day was long. Take good boots.'),
    ('cinque_terre', 'daniel', 4, 'The path between Vernazza and Monterosso is worth the whole trip.'),
    ('cinque_terre', 'malika', 5, 'Chiara found a small beach without people. Perfect three days.'),
    ('lucca', 'aziz', 3, 'Nice city, but the bikes were old. The tower with the trees is great.'),
    ('lucca', 'malika', 4, 'A calm and pretty day. Good for families.'),
    ('colosseum', 'daniel', 5, 'I did not expect to be alone in the arena. Giulia tells history like a detective story.'),
    ('grand_canal', 'aziz', 5, 'I almost fell into the water two times and I loved it.'),
    ('grand_canal', 'malika', 4, 'Rowing is harder than it looks. Great morning with Marco.'),
]

# (traveler, picture file of the tour)
FAVORITES = [
    ('daniel', 'amalfi'), ('daniel', 'como'), ('daniel', 'langhe'),
    ('aziz', 'vesuvius'), ('aziz', 'amalfi'), ('aziz', 'pisa'),
    ('malika', 'bologna_food'), ('malika', 'chianti'), ('malika', 'amalfi'),
]
