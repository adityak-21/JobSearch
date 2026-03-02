import requests
import time
from playwright.sync_api import sync_playwright
import urllib.parse
from bs4 import BeautifulSoup
import random

def discover_links(companies, tech_keywords, target_locations, exclude_keywords):
    job_list = []
    seen_urls = set()
    print("🚀 Firing 5-Engine ATS JSON API Scraper...")
    headers = {"Accept": "application/json"}
    
    for company in companies:        
        # --- 1. GREENHOUSE ---
        try:
            gh_res = requests.get(f"https://boards-api.greenhouse.io/v1/boards/{company}/jobs", headers=headers, timeout=4)
            if gh_res.status_code == 200:
                for job in gh_res.json().get("jobs", []):
                    title, loc = job.get("title", "").lower(), job.get("location", {}).get("name", "").lower()
                    if any(x in loc for x in target_locations) and any(k.lower() in title for k in tech_keywords):
                        if not any(bad.lower() in title for bad in exclude_keywords):
                            url = job.get("absolute_url")
                            if url and url not in seen_urls:
                                seen_urls.add(url)
                                job_list.append({"company": company, "url": url})
        except: pass

        # --- 2. LEVER ---
        try:
            lv_res = requests.get(f"https://api.lever.co/v0/postings/{company}", headers=headers, timeout=4)
            if lv_res.status_code == 200:
                for job in lv_res.json():
                    title, loc = job.get("text", "").lower(), job.get("categories", {}).get("location", "").lower()
                    if any(x in loc for x in target_locations) and any(k.lower() in title for k in tech_keywords):
                        if not any(bad.lower() in title for bad in exclude_keywords):
                            url = job.get("hostedUrl")
                            if url and url not in seen_urls:
                                seen_urls.add(url)
                                job_list.append({"company": company, "url": url})
        except: pass

        # --- 3. SMARTRECRUITERS ---
        try:
            sr_res = requests.get(f"https://api.smartrecruiters.com/v1/companies/{company}/postings", headers=headers, timeout=4)
            if sr_res.status_code == 200:
                for job in sr_res.json().get("content", []):
                    title = job.get("name", "").lower()
                    loc = job.get("location", {}).get("city", "").lower() + " " + job.get("location", {}).get("country", "").lower()
                    if job.get("customField", {}).get("remote", False): loc += " remote"
                    if any(x in loc for x in target_locations) and any(k.lower() in title for k in tech_keywords):
                        if not any(bad.lower() in title for bad in exclude_keywords):
                            url = f"https://jobs.smartrecruiters.com/{company}/{job.get('id')}"
                            if url not in seen_urls:
                                seen_urls.add(url)
                                job_list.append({"company": company, "url": url})
        except: pass

        # --- 4. BREEZY HR ---
        try:
            bz_res = requests.get(f"https://{company}.breezy.hr/json", headers=headers, timeout=4)
            if bz_res.status_code == 200:
                for job in bz_res.json():
                    title, loc = job.get("name", "").lower(), job.get("location", {}).get("name", "").lower()
                    if job.get("is_remote"): loc += " remote"
                    if any(x in loc for x in target_locations) and any(k.lower() in title for k in tech_keywords):
                        if not any(bad.lower() in title for bad in exclude_keywords):
                            url = job.get("url")
                            if url and url not in seen_urls:
                                seen_urls.add(url)
                                job_list.append({"company": company, "url": url})
        except: pass

        # --- 5. RECRUITEE ---
        try:
            rc_res = requests.get(f"https://{company}.recruitee.com/api/offers", headers=headers, timeout=4)
            if rc_res.status_code == 200:
                for job in rc_res.json().get("offers", []):
                    title, loc = job.get("title", "").lower(), job.get("location", "").lower()
                    if job.get("remote"): loc += " remote"
                    if any(x in loc for x in target_locations) and any(k.lower() in title for k in tech_keywords):
                        if not any(bad.lower() in title for bad in exclude_keywords):
                            url = job.get("careers_url")
                            if url and url not in seen_urls:
                                seen_urls.add(url)
                                job_list.append({"company": company, "url": url})
        except: pass

    return job_list

def scrape_linkedin_guest(tech_keywords, target_locations, exclude_keywords):
    linkedin_links = []
    seen_urls = set()
    print("🚀 Firing LinkedIn Guest API Loophole...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }

    for loc in target_locations:
        for keyword in tech_keywords:
            print(f"📡 Querying LinkedIn for: {keyword} in {loc}...")
            url = f"https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={urllib.parse.quote(keyword)}&location={urllib.parse.quote(loc)}&start=0"
            
            try:
                res = requests.get(url, headers=headers, timeout=10)
                if res.status_code == 200:
                    soup = BeautifulSoup(res.text, 'html.parser')
                    
                    # Target the whole card so we can extract the specific company name
                    for card in soup.find_all('div', class_='base-card'):
                        link_tag = card.find('a', class_='base-card__full-link')
                        comp_tag = card.find('h4', class_='base-search-card__subtitle')
                        
                        if link_tag:
                            title = link_tag.text.strip().lower()
                            link = link_tag['href'].split('?')[0]
                            company = comp_tag.text.strip() if comp_tag else "LinkedIn"
                            
                            if not any(bad.lower() in title for bad in exclude_keywords):
                                if link not in seen_urls:
                                    seen_urls.add(link)
                                    linkedin_links.append({"company": company, "url": link})
                                    
                elif res.status_code == 429:
                    print("⚠️ LinkedIn Rate Limit hit. They caught us. Moving on...")
                    break
                time.sleep(3) 
            except Exception as e:
                print(f"⚠️ LinkedIn error: {e}")

    return linkedin_links

def generate_linkedin_xray(company_name):
    query = f'site:linkedin.com/in/ "{company_name}" ("IIT Kanpur" OR "IITK")'
    return f"https://www.google.com/search?q={query.replace(' ', '+')}"

def find_iitk_alum(company):
    print(f"🕵️‍♂️ Hunting for IITK Alumni at {company.capitalize()}...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9"
    }
    
    query = f'site:linkedin.com/in/ "{company}" ("IIT Kanpur" OR "IITK")'
    url = f"https://www.bing.com/search?q={urllib.parse.quote(query)}"
    
    try:
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')
        
        for a_tag in soup.find_all('a', href=True):
            link = a_tag['href']
            
            if "linkedin.com/in/" in link and "bing.com" not in link and "/dir/" not in link:
                title = a_tag.text.strip()
                
                if title:
                    name = title.split('-')[0].strip()
                    if "|" in name: name = name.split('|')[0].strip()
                    if "..." in name: name = name.replace("...", "").strip()
                    
                    if len(name) > 3 and len(name) < 30:
                        print(f"🎓 Found Alum: {name}!")
                        time.sleep(random.uniform(2, 4)) # Polite delay
                        return {"name": name, "url": link}
                        
        print(f"⚠️ No IITK alumni found on page 1 for {company}.")
        time.sleep(random.uniform(2, 4))
        return None
        
    except Exception as e:
        print(f"⚠️ Alum search failed: {e}")
        return None

def scrape_jd(url):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            page.goto(url, timeout=15000)
            text = page.inner_text("body")
        except:
            text = ""
        browser.close()
        return text