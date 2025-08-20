

import re
import requests
import time
from bs4 import BeautifulSoup
from ddgs import DDGS

# Extract emails from text
def extract_emails(text):
    return list(set(re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)))

# Extract LinkedIn profile links from text
def extract_linkedin(text):
    return list(set(re.findall(r"https?://(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+", text)))

# Attempt to extract name and role/beat from webpage
def extract_name_role(soup):
    name, role = "", ""
    # Try meta tags
    if soup.find("meta", property="og:title"):
        name = soup.find("meta", property="og:title")["content"]
    if soup.find("meta", property="og:description"):
        role = soup.find("meta", property="og:description")["content"]
    # Fallback: first h1/h2
    if not name and soup.find("h1"):
        name = soup.find("h1").get_text(strip=True)
    if not role and soup.find("h2"):
        role = soup.find("h2").get_text(strip=True)
    return name, role

# Collect journalist emails and other fields continuously until no new URLs
def collect_journalists_emails(query):
    results = []
    seen_urls = set()  # Track URLs to avoid duplicates

    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=None):  # Fetch all available
            url = r.get("href")
            if not url or url in seen_urls:
                continue

            seen_urls.add(url)
            for attempt in range(3):  # Retry logic
                try:
                    response = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.text, "html.parser")
                        emails = extract_emails(response.text)
                        linkedin = extract_linkedin(response.text)
                        name, role = extract_name_role(soup)
                        country = ""  # Optional: can infer from domain
                        notes = ""    # Optional: any extra info

                        results.append({
                            "query": query,
                            "url": url,
                            "name": name,
                            "role": role,
                            "emails": emails,
                            "linkedin": linkedin,
                            "country": country,
                            "notes": notes
                        })
                    break  # Break retry loop if successful
                except requests.exceptions.RequestException as e:
                    print(f"⚠️ Attempt {attempt+1} failed for {url}: {e}")
                    time.sleep(3)
                    continue

            time.sleep(2)  # polite delay

    return results
