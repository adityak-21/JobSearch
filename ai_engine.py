from google import genai
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import os
from dotenv import load_dotenv
from groq import Groq
import json
import re

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_draft(prompt):
    chat_completion = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        # model="llama-3.3-70b-versatile", # High quality, free
        model="llama-3.1-8b-instant"
    )
    return chat_completion.choices[0].message.content


def evaluate_match(jd_text, resume_text, user_intent):
    clean_jd = " ".join(jd_text.split())
    
    short_jd = clean_jd[:3500] 
    
    jd_lower = short_jd.lower()
    bad_exp_patterns = [r"3\+", r"4\+", r"5\+", r"6\+", r"7\+", r"10\+", r"3-5\s*years", r"4-6\s*years"]
    for pattern in bad_exp_patterns:
        if re.search(pattern, jd_lower):
            print("   ↳ 🛑 Auto-Killed: Found senior experience requirement.")
            return False

    # 3. THE AI EVALUATOR (With strict Chain-of-Thought prompting)
    prompt = f"""
    Evaluate if this Job Description is a strict match for this Candidate.
    
    Candidate's Strict Requirements: {user_intent}
    
    Candidate Resume: {resume_text[:600]}
    
    Job Description: {short_jd}
    
    RULES:
    1. EXPLICIT EXPERIENCE CHECK: Scan the Job Description for "years of experience". If it asks for 3 or more years, you MUST return NO. 
    2. If the job violates any other of the Candidate's Strict Requirements (like being a PM or wrapper company), return NO.
    3. If it passes all checks, return YES.
    
    Answer ONLY YES or NO. Do not explain.
    """
    
    try:
        response = generate_draft(prompt)
        return "YES" in response.upper()
    except Exception as e:
        print(f"⚠️ AI Eval Error: {e}")
        return False

def write_email(alum_name, company, job_url, resume_text):
    prompt = f"Write a 3-sentence referral email to {alum_name} at {company} for {job_url}. I am an IITK alum. My resume: {resume_text}. Look deeply for company profile. the job requirements. How my experience, skills align with them. how can i contribute."
    response = generate_draft(prompt)
    return response
