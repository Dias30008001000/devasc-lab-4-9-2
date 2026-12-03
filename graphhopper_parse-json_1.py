import os
import requests
import urllib.parse

geocode_url = "https://graphhopper.com/api/1/geocode?"
key = os.getenv("GRAPHHOPPER_API_KEY", "YOUR_API_KEY")
loc1 = "Washington, D.C."
url = geocode_url + urllib.parse.urlencode({"q": loc1, "limit": "1", "key": key})

response = requests.get(url)
json_data = response.json()
json_status = response.status_code

print("Status:", json_status)
print(json_data)

if json_status == 200 and len(json_data["hits"]) != 0:
    lat = json_data["hits"][0]["point"]["lat"]
    lng = json_data["hits"][0]["point"]["lng"]
    print(f"lat: {lat}, lng: {lng}")


