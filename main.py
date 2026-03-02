import ai_engine, scraper, gmail_lib, sheets_lib
import time

def main():
    with open("resume.txt", "r") as f:
        my_resume = f.read()

    target_companies = [
        "anthropic", "scaleapi", "cohere", "huggingface", "pinecone", "databricks", 
        "snowflake", "confluent", "rubrik", "glean", "together", "cerebras",
        
        "razorpay", "postman", "coindcx", "cred", "groww", "zerodha", "meesho",
        "swiggy", "zomato", "dream11", "browserstack", "unacademy", "upstox",
        "phonepe", "bharatpe", "sharechat", "ola", "atherenergy", "dunzo",
        
        "stripe", "atlassian", "mongodb", "plaid", "notion", "figma", "airbyte",
        "supabase", "vercel", "cloudflare", "datadog", "twilio", "hashicorp",
        "canva", "miro", "gitlab", "github", "discord", "reddit", "lyft", "uber",
        "airbnb", "doordash", "instacart", "robinhood", "coinbase", "kraken",
        "gemini", "ripple", "chainlink", "alchemy", "consensys", "polygon",
        "okta", "crowdstrike", "zscaler", "paloaltonetworks", "fortinet",
        
        "ramp", "brex", "rippling", "gusto", "deel", "remote", "oyster",
        "linear", "retool", "webflow", "contentful", "sanity", "algolia"
    ]
    
    tech_keywords = ["software", "backend", "systems", "c++", "ai", "machine learning", "data engineer", "developer"]
    target_locations = ["india", "remote", "bengaluru", "bangalore", "gurugram", "gurgaon", "noida", "hyderabad", "pune"]
    exclude_keywords = []
    
    min_tech_keywords = ["software", "backend", "systems", "c++", "ai"]
    min_target_locations = ["india", "remote"]
    
    strict_intent = "I am an SDE 1 looking for deep tech, backend, or systems roles. Avoid any roles which ask for experience greater than 2 years, this is atmost priority. I want to work at a company that is doing cutting-edge work in AI, machine learning, data, or building complex backend systems. I am open to remote roles but prefer companies with offices in India. I want to avoid product management, design, and data analyst roles. I want to avoid large FAANG companies and big consulting firms. I want to avoid any wrapper companies that do not do original research or development work (e.g., companies that primarily do reselling, system integration, or white-labeling of other products)."

    print(f"🔎 Scanning {len(target_companies)} companies across 5 ATS platforms...")
    # ats_jobs = scraper.discover_links(target_companies, tech_keywords, target_locations, exclude_keywords)
    # li_jobs = scraper.scrape_linkedin_guest(tech_keywords, target_locations, exclude_keywords)
    ats_jobs = scraper.discover_links(target_companies, tech_keywords, target_locations, exclude_keywords)
    li_jobs = scraper.scrape_linkedin_guest(min_tech_keywords, min_target_locations, exclude_keywords)
    jobs = ats_jobs + li_jobs
    print(f"✅ Total highly-qualified API links found: {len(jobs)}")
    
    for job_data in jobs:
        company = job_data["company"]
        url = job_data["url"]
        print(f"\n📖 Reading JD: {url}")
        jd_text = scraper.scrape_jd(url)
        time.sleep(2)
        if len(jd_text) < 200: continue
        
        if ai_engine.evaluate_match(jd_text, my_resume, strict_intent):
            print(f"🔥 MASSIVE MATCH: {company}!")
            alum_data = scraper.find_iitk_alum(company)
            if alum_data:
                alum_name = alum_data["name"]
                alum_link = alum_data["url"]
                email_subject = f"IITK / Referral: {company} - {alum_name}"
            else:
                alum_name = "Hiring Team"
                alum_link = "No alum found"
                email_subject = f"IITK / Referral: {company}"
            body = ai_engine.write_email(alum_name, company, url, my_resume)
            gmail_lib.push_to_drafts(email_subject, body)
            sheets_lib.log_job(company, url, f"High Match - Drafted to {alum_name}", alum_link)            

        else:
            print(f"❌ Failed Strict Intent Check: {company}")
            sheets_lib.log_job(company, url, "Low Match", "")

if __name__ == "__main__":
    main()