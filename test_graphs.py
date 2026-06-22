import os
import sys
import django

os.environ['DJANGO_SETTINGS_MODULE'] = 'realestate.settings'
django.setup()

from realestate_app.db import get_collection
from realestate_app.views import _generate_graphs

col     = get_collection()
results = list(col.find({}, {'_id': 0}).limit(50))

print(f"Records fetched : {len(results)}")
print(f"Columns         : {list(results[0].keys())}")

g1, g2, err = _generate_graphs(results)

print(f"Graph 1 URL     : {g1}")
print(f"Graph 2 URL     : {g2}")
print(f"Error           : {err}")

if g1 and g2:
    print("\n✅ Both graphs generated successfully!")
elif g1 or g2:
    print("\n⚠️  Only one graph generated.")
else:
    print("\n❌ No graphs generated. Error:", err)
