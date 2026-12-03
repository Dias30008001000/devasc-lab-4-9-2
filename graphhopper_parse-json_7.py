import os
import urllib.parse
import requests

geocode_url = "https://graphhopper.com/api/1/geocode?"
route_url = "https://graphhopper.com/api/1/route?"
key = os.getenv("GRAPHHOPPER_API_KEY", "YOUR_API_KEY")
allowed_vehicles = ["car", "bike", "foot"]


def geocoding(location, key):
    while location == "":
        location = input("Enter the location again: ")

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

    if json_status == 401:
        print(f"Error ({json_status}): {json_data.get('message', 'Unauthorized')}")
    else:
        print(f"Geocoding API status: {json_status}. Location not found: '{location}'.")
    return json_status, None, None, location


while True:
    loc1 = input("Starting Location: ")
    if loc1.lower() in ("quit", "q"):
        break

    loc2 = input("Destination: ")
    if loc2.lower() in ("quit", "q"):
        break

    orig = geocoding(loc1, key)
    dest = geocoding(loc2, key)
    print("=================================================")

    if orig[0] == 200 and dest[0] == 200:
        vehicle = input("Enter a vehicle profile (car, bike, foot): ").strip().lower()
        if vehicle not in allowed_vehicles:
            print("Invalid vehicle profile. Using 'car'.")
            vehicle = "car"

        op = f"&point={orig[1]}%2C{orig[2]}"
        dp = f"&point={dest[1]}%2C{dest[2]}"
        paths_url = route_url + urllib.parse.urlencode({"key": key, "vehicle": vehicle}) + op + dp

        paths_response = requests.get(paths_url)
        paths_status = paths_response.status_code
        paths_data = paths_response.json()

        print(f"Routing API Status: {paths_status}\nRouting API URL:\n{paths_url}")
        print("=================================================")

        if paths_status == 200 and paths_data.get("paths"):
            path0 = paths_data["paths"][0]
            distance_m = path0["distance"]
            time_ms = path0["time"]

            miles = distance_m / 1000 / 1.61
            km = distance_m / 1000

            sec = int(time_ms / 1000 % 60)
            minute = int(time_ms / 1000 / 60 % 60)
            hr = int(time_ms / 1000 / 3600)

            print(f"Directions from {orig[3]} to {dest[3]} by {vehicle}")
            print("=================================================")
            print(f"Distance Traveled: {miles:.1f} miles / {km:.1f} km")
            print("Trip Duration: {0:02d}:{1:02d}:{2:02d}".format(hr, minute, sec))
            print("=================================================")

            for step in path0.get("instructions", []):
                step_text = step.get("text", "")
                step_dist = step.get("distance", 0.0)
                print(f"{step_text} ( {step_dist / 1000:.1f} km / {step_dist / 1000 / 1.61:.1f} miles )")

            print("=================================================")
        else:
            print("Error message:", paths_data.get("message", "Unable to calculate route."))
            print("=================================================")