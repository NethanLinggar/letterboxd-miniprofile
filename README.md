# letterboxd-miniprofile

A (static) tool for displaying Letterboxd profiles in an embeddable iframe.

Inspired by [steam-miniprofile](https://github.com/gamer2810/steam-miniprofile) by gamer2810.

## How It Works

The HTML file is hosted on GitHub Pages and reads profile data from a static `profile.json` file sitting next to it in the same repo. There is no live server or API call involved anymore, since Cloudflare blocking requests became much more robust.

### Why not a live CORS server?

This project originally used a separate CORS-enabled scraper deployed on Vercel that scraped Letterboxd on every page load, since Letterboxd has no public API.

That stopped working since Letterboxd is now protected by Cloudflare, which began blocking requests from datacenter/cloud IP ranges. The scraper worked reliably from a local machine (a residential IP) but consistently got blocked with a 403 once deployed to any cloud host. Rewriting the scraper to better mimic a real browser (matching TLS/HTTP fingerprints, not just headers) didn't help, since the block appears to be tied to IP reputation rather than request fingerprinting.

There was no free, reliable way to run the scraper live in the cloud, this project switched to a static-data approach instead:
1. `profile.json` holds the current profile data (avatar, stats, favorite films with posters).
2. It's refreshed manually, occasionally, by running a local script from a residential IP.
3. The HTML page just fetches `./profile.json` as a static file, no live scraping on page load.

The tradeoff is the profile data only shows my profile and updates when manually refreshed, rather than reflecting live Letterboxd activity.

### Refreshing profile.json

Profile data is regenerated locally, not automatically. `refresh_profile.py` lives in this repo, alongside `index.html` and `profile.json`.
1. From the repo root, install dependencies: `pip install -r requirements.txt`
2. Create a `.env` file with `TMDB_API_KEY=your_tmdb_api_key`
3. Run: `python refresh_profile.py your_letterboxd_username`
4. This scrapes the public profile page and TMDb (for poster images) and overwrites `profile.json`.
5. Commit and push the updated `profile.json`.

The Vercel deployment is no longer used by this project.

## How To Use

Load the following URL in an iframe:

```
https://nethanlinggar.github.io/letterboxd-miniprofile/
```

### Parameters

~~- `user` - Your Letterboxd username (required)~~
- `favorites` - Set to `true` to display Top 4 films (optional)
- `unclickable` - Set to `true` to disable clicking (optional)

Note: there is no `user` parameter anymore. The profile shown is whichever data is currently in `profile.json` (see "How It Works" below) — this is now a single-profile embed rather than a general "any username" embed.

### Example

```html
<iframe
  src="https://nethanlinggar.github.io/letterboxd-miniprofile/?favorites=true&unclickable=true"
  className="w-[332px] h-[280px]"
  allow="encrypted-media"
  allowFullScreen
  title="Letterboxd Embed"
/>
```
<img width="332" height="280" alt="nethanlinggar_github_io__letterboxd-miniprofile_-modified" src="https://github.com/user-attachments/assets/8aefd83d-c724-4736-853f-c218fe3280e4" />

## About

This is a personal tool of mine created to embed my Letterboxd profile on [my website](https://nethans-website.vercel.app/). It's intentionally minimal, but it gets the job done.