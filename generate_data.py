import pandas as pd
import numpy as np
import random
import os

np.random.seed(42)
random.seed(42)

cities = [
    ('New York','USA'),('Los Angeles','USA'),('Chicago','USA'),('Houston','USA'),('Miami','USA'),
    ('Phoenix','USA'),('Dallas','USA'),('Seattle','USA'),('Boston','USA'),('Denver','USA'),
    ('London','UK'),('Manchester','UK'),('Birmingham','UK'),('Leeds','UK'),('Glasgow','UK'),
    ('Paris','France'),('Lyon','France'),('Marseille','France'),('Toulouse','France'),('Nice','France'),
    ('Berlin','Germany'),('Munich','Germany'),('Hamburg','Germany'),('Frankfurt','Germany'),('Cologne','Germany'),
    ('Dubai','UAE'),('Abu Dhabi','UAE'),('Sharjah','UAE'),
    ('Tokyo','Japan'),('Osaka','Japan'),('Kyoto','Japan'),('Yokohama','Japan'),
    ('Sydney','Australia'),('Melbourne','Australia'),('Brisbane','Australia'),('Perth','Australia'),
    ('Toronto','Canada'),('Vancouver','Canada'),('Montreal','Canada'),('Calgary','Canada'),
    ('Singapore','Singapore'),
    ('Mumbai','India'),('Delhi','India'),('Bangalore','India'),('Hyderabad','India'),('Chennai','India'),
    ('Shanghai','China'),('Beijing','China'),('Shenzhen','China'),('Guangzhou','China'),
    ('Seoul','South Korea'),('Busan','South Korea'),
    ('Sao Paulo','Brazil'),('Rio de Janeiro','Brazil'),
    ('Cape Town','South Africa'),('Johannesburg','South Africa'),
    ('Amsterdam','Netherlands'),('Rotterdam','Netherlands'),
    ('Barcelona','Spain'),('Madrid','Spain'),('Valencia','Spain'),
    ('Rome','Italy'),('Milan','Italy'),('Naples','Italy'),
    ('Zurich','Switzerland'),('Geneva','Switzerland'),
    ('Vienna','Austria'),('Stockholm','Sweden'),('Oslo','Norway'),('Copenhagen','Denmark'),
    ('Lisbon','Portugal'),('Athens','Greece'),('Istanbul','Turkey'),
    ('Cairo','Egypt'),('Nairobi','Kenya'),('Lagos','Nigeria'),
    ('Kuala Lumpur','Malaysia'),('Bangkok','Thailand'),('Jakarta','Indonesia'),('Manila','Philippines'),
    ('Mexico City','Mexico'),('Buenos Aires','Argentina'),('Lima','Peru'),('Bogota','Colombia'),
    ('Riyadh','Saudi Arabia'),('Doha','Qatar'),('Kuwait City','Kuwait'),
    ('Warsaw','Poland'),('Prague','Czech Republic'),('Budapest','Hungary'),('Bucharest','Romania'),
    ('Helsinki','Finland'),('Brussels','Belgium'),('Dublin','Ireland'),
    ('Auckland','New Zealand'),('Casablanca','Morocco'),('Accra','Ghana'),
]

ptypes   = ['Apartment', 'House', 'Villa', 'Condo', 'Studio', 'Penthouse', 'Townhouse', 'Duplex']
statuses = ['Available', 'Sold', 'Under Contract', 'Rented']
furnish  = ['Furnished', 'Unfurnished', 'Semi-Furnished']
views    = ['City View', 'Garden View', 'Sea View', 'Mountain View', 'No View']

rows = []
for i in range(1, 1001):
    city, country = random.choice(cities)
    ptype   = random.choice(ptypes)
    beds    = random.randint(1, 6)
    baths   = random.randint(1, max(1, beds))
    area    = random.randint(350, 7000)
    year    = random.randint(1975, 2024)
    price   = int(round(random.uniform(40000, 4500000), -3))
    status  = random.choices(statuses, weights=[50, 30, 10, 10])[0]
    rating  = round(random.uniform(2.5, 5.0), 1)
    garage  = random.choice([0, 1, 2])
    floor   = random.randint(0, 40)
    furn    = random.choice(furnish)
    view    = random.choice(views)
    rows.append([i, city, country, ptype, beds, baths, area, price,
                 year, status, rating, garage, floor, furn, view])

columns = [
    'id', 'location', 'country', 'property_type', 'bedrooms', 'bathrooms',
    'area_sqft', 'price_usd', 'year_built', 'status', 'rating',
    'garage_spaces', 'floor_number', 'furnishing', 'view_type'
]

df = pd.DataFrame(rows, columns=columns)
out = os.path.join('data', 'world_real_estate_data.csv')
df.to_csv(out, index=False)
print(f"Generated {len(df)} rows x {len(df.columns)} columns -> {out}")
print(df.head(3).to_string())
