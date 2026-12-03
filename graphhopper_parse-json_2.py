import os
import urllib.parse
import requests

geocode_url = "https://graphhopper.com/api/1/geocode?"
key = os.getenv("GRAPHHOPPER_API_KEY", "YOUR_API_KEY")


def geocoding(location, key):
    url = geocode_url + urllib.parse.urlencode({"q": location, "limit": "1", "key": key})

    response = requests.get(url)
    json_data = response.json()
    json_status = response.status_code

    if json_status == 200 and len(json_data["hits"]) != 0:
        hit = json_data["hits"][0]
        lat = hit["point"]["lat"]
        lng = hit["point"]["lng"]

        name = hit["name"]
        country = hit.get("country", "")
        state = hit.get("state", "")
        osm_value = hit.get("osm_value", "")

        if country and state:
            new_loc = f"{name}, {state}, {country}"
        elif country:
            new_loc = f"{name}, {country}"
        else:
            new_loc = name

        print(f"Geocoding API URL for {new_loc} ({osm_value}):\n{url}")
        return json_status, lat, lng, new_loc

    return json_status, None, None, location


if __name__ == "__main__":
    print(geocoding("Berlin", key))