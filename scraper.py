# scraper.py
# Sťahovanie a parsovanie organických výsledkov 1. strany Google.

import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs

# Ak je k dispozícii kľúč, použijem SerpAPI (stabilné proti consent/429).
SERPAPI_KEY = os.environ.get("SERPAPI_KEY", "").strip()

# Hlavičky + cookie pre priame volanie Googlu (nie vždy obídu consent).
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "cs-CZ,cs;q=0.9,sk;q=0.8,en;q=0.7",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "Referer": "https://www.google.com/",
}
COOKIES = {"CONSENT": "YES+1"}

def clean_google_href(href: str) -> str:
    """Rozbalí google wrapper /url?q=<target> -> <target>."""
    if href and href.startswith("/url?"):
        qs = parse_qs(urlparse(href).query)
        if "q" in qs and qs["q"]:
            return qs["q"][0]
    return href or ""

# -------- Priamy fetch + HTML parser --------

def _http_get_serp(query: str, hl: str = "cs") -> tuple[str, str]:
    url = "https://www.google.com/search"
    params = {"q": query, "hl": hl, "gl": "cz", "num": "10", "pws": "0"}
    resp = requests.get(
        url, params=params, headers=DEFAULT_HEADERS, cookies=COOKIES, timeout=15, allow_redirects=True
    )
    resp.raise_for_status()
    return resp.url, resp.text

def parse_results(html: str) -> list[dict]:
    """Vytiahne organické výsledky z HTML Google SERP (1. strana)."""
    soup = BeautifulSoup(html, "lxml")
    results: list[dict] = []

    # Viac selektorov kvôli rôznym variantom rozloženia
    containers = soup.select(
        "div#search div.tF2Cxc, "
        "div#search div.MjjYud, "
        "div#search div.g.Ww4FFb, "
        "div#search div.g"
    )

    pos = 1
    for c in containers:
        a = (c.select_one("div.yuRUbf a")
             or c.select_one("a:has(h3)")
             or c.find("a", href=True))
        h3 = c.select_one("h3") or (a.find("h3") if a else None)
        if not a or not h3:
            continue

        href = clean_google_href(a.get("href", ""))
        if not href:
            continue

        try:
            if "google." in urlparse(href).netloc:
                continue
        except Exception:
            pass

        title = h3.get_text(strip=True)
        snippet_el = (c.select_one("div.VwiC3b")
                      or c.select_one("div.IsZvec")
                      or c.select_one("span.aCOpRe"))
        snippet = snippet_el.get_text(" ", strip=True) if snippet_el else ""

        if not title or not href or href.startswith("#"):
            continue

        results.append({
            "position": pos,
            "title": title,
            "link": href,
            "snippet": snippet
        })
        pos += 1

    return results

# -------- SerpAPI fallback (stabilné) --------

def fetch_via_serpapi(query: str, hl: str = "cs") -> list[dict]:
    resp = requests.get(
        "https://serpapi.com/search.json",
        params={
            "engine": "google",
            "q": query,
            "hl": hl,
            "gl": "cz",
            "num": "10",
            "api_key": SERPAPI_KEY,
        },
        timeout=20,
    )
    resp.raise_for_status()
    data = resp.json()
    org = data.get("organic_results", []) or []
    out = []
    for item in org:
        out.append({
            "position": item.get("position"),
            "title": item.get("title"),
            "link": item.get("link"),
            "snippet": item.get("snippet") or "",
        })
    return [r for r in out if r.get("title") and r.get("link")]

# -------- Verejná funkcia pre appku --------

def fetch_google_results(query: str, hl: str = "cs") -> list[dict]:
    """
    Ak je nastavený SERPAPI_KEY -> použijem SerpAPI (stabilné).
    Inak skúsim priamy fetch + parser (môže naraziť na consent/429).
    """
    if SERPAPI_KEY:
        try:
            return fetch_via_serpapi(query, hl=hl)
        except Exception:
            # bez paniky – skúsim priamy fetch
            pass

    final_url, html = _http_get_serp(query, hl=hl)

    # Priamy fetch vie niekedy vrátiť consent/antibot
    if "consent.google" in final_url or "unusual traffic" in html.lower():
        raise RuntimeError("Google vrátil consent/antibot stránku (429). Zkuste jinou síť nebo použijte SERPAPI_KEY.")

    return parse_results(html)