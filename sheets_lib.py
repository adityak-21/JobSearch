from googleapiclient.discovery import build
import gmail_lib
import os

SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")

def log_job(company, job_url, status, alum_link):
    creds = gmail_lib.get_google_creds()
    service = build('sheets', 'v4', credentials=creds)
    
    row_data = [company, job_url, status, alum_link]
    body = {'values': [row_data]}
    
    try:
        service.spreadsheets().values().append(
            spreadsheetId=SPREADSHEET_ID, 
            range="Sheet1!A:D",
            valueInputOption="USER_ENTERED", 
            body=body
        ).execute()
        print(f"📈 Logged {company} to Google Sheets!")
    except Exception as e:
        print(f"⚠️ Failed to log to sheet: {e}")