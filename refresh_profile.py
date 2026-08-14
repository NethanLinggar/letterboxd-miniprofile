"""
Run this locally whenever you want to refresh your Letterboxd profile data.
It scrapes your public profile and writes the result to profile.json,
which your iframe HTML reads as a static file (no live server needed).

Usage:
    python refresh_profile.py your_letterboxd_username

Requires:
    pip install curl_cffi beautifulsoup4 requests python-dotenv
"""

import sys
import json
import os
from bs4 import BeautifulSoup
from curl_cffi import requests as curl_requests
import requests
from dotenv import load_dotenv

load_dotenv()

TMDB_API_KEY = os.environ.get('TMDB_API_KEY')
TMDB_BASE_URL = 'https://api.themoviedb.org/3'
TMDB_IMAGE_BASE_URL = 'https://image.tmdb.org/t/p/w500'

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
}


def get_poster_from_tmdb(movie_name, year=None):
    try:
        params = {'api_key': TMDB_API_KEY, 'query': movie_name}
        if year:
            params['year'] = year
        response = requests.get(f"{TMDB_BASE_URL}/search/movie", params=params, timeout=10)
        if response.status_code == 200:
            results = response.json().get('results', [])
            if results and results[0].get('poster_path'):
                return f"{TMDB_IMAGE_BASE_URL}{results[0]['poster_path']}"
    except Exception as e:
        print(f"TMDb error: {e}")
    return None


def scrape_profile(username):
    url = f"https://letterboxd.com/{username}/"
    response = curl_requests.get(url, headers=HEADERS, timeout=10, impersonate="chrome")
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')

    avatar = None
    avatar_tag = soup.select_one('.profile-avatar .avatar.-large img')
    if avatar_tag:
        avatar = avatar_tag.get('src')

    display_name = None
    name_tag = soup.select_one('h1.person-display-name .label')
    if name_tag:
        display_name = name_tag.text.strip()

    stats = {}
    for stat in soup.select('h4.profile-statistic'):
        value = stat.select_one('.value')
        definition = stat.select_one('.definition')
        if value and definition:
            key = definition.text.strip().lower().replace(' ', '_')
            try:
                stats[key] = int(value.text.strip().replace(',', ''))
            except ValueError:
                stats[key] = value.text.strip()

    favorites = []
    fav_section = soup.select_one('section#favourites')
    if fav_section:
        for item in fav_section.select('.react-component[data-item-name]'):
            name = item.get('data-item-name', '')
            slug = item.get('data-item-slug', '')
            year = None
            movie_name = name
            if '(' in name and name.endswith(')'):
                year = name.rsplit('(', 1)[-1].rstrip(')')
                movie_name = name.rsplit('(', 1)[0].strip()

            poster = get_poster_from_tmdb(movie_name, year)
            favorites.append({'name': name, 'slug': slug, 'poster': poster})

    return {
        'avatar': avatar,
        'display_name': display_name,
        'user_url': f"https://letterboxd.com/{username}/",
        'films_watched': stats.get('films', 0),
        'this_year': stats.get('this_year', 0),
        'lists': stats.get('list', stats.get('lists', 0)),
        'following': stats.get('following', 0),
        'followers': stats.get('followers', 0),
        'favorites': favorites,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python refresh_profile.py your_letterboxd_username")
        sys.exit(1)

    username = sys.argv[1]
    print(f"Scraping profile for '{username}'...")

    try:
        data = scrape_profile(username)
    except Exception as e:
        print(f"Failed to scrape profile: {e}")
        sys.exit(1)

    with open("profile.json", "w") as f:
        json.dump(data, f, indent=2)

    print("Done. Wrote profile.json")
    print("Copy this file into your letterboxd-miniprofile repo and push/commit it.")