import requests
import os

UNSPLASH_ACCESS_KEY = '5XVb7zXooATennPVY6MwVl4l8oC0sSxdiENWPs3Pn5U'

def fetch_unsplash_images(keyword, num_images=3):

    url = "https://api.unsplash.com/photos/random"

    headers = {
        "Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"
    }

    params = {
        "query": keyword,
        "count": num_images,
        "orientation": "portrait"
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code != 200:
        print("Unsplash error:", response.text)
        return []

    data = response.json()

    return [img["urls"]["regular"] for img in data]
