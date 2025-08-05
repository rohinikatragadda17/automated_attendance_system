import gspread
import pandas as pd
from datetime import datetime
from oauth2client.service_account import ServiceAccountCredentials

def authenticate_google_sheets(credentials_file):
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/spreadsheets"]
    creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_file, scope)
    client = gspread.authorize(creds)
    return client

def get_sheet_data(client, sheet_name):
    sheet = client.open(sheet_name).sheet1
    data = pd.DataFrame(sheet.get_all_records())
    return sheet, data

def update_attendance(master_sheet_name, attendance_sheet_name, credentials_file):
    client = authenticate_google_sheets(credentials_file)
    
    # Load master student list
    master_sheet, master_data = get_sheet_data(client, master_sheet_name)
    
    # Load daily attendance data
    attendance_sheet, attendance_data = get_sheet_data(client, attendance_sheet_name)
    
    # Extract roll numbers
    present_roll_numbers = set(attendance_data["roll_number"].astype(str))
    
    # Mark attendance
    today_date = datetime.today().strftime("%d/%m/%Y")
    master_data[today_date] = master_data["roll_number"].astype(str).apply(lambda x: "Present" if x in present_roll_numbers else "Absent")
    
    # Update Google Sheet
    master_sheet.update([master_data.columns.values.tolist()] + master_data.values.tolist())
    print(f"Attendance updated for {today_date}.")
    
if _name_ == "_main_":
    credentials_file = "your_google_credentials.json"  # Change to actual credentials file
    master_sheet_name = "Master Student List"  # Change to actual sheet name
    attendance_sheet_name = "Daily Attendance"  # Change to actual sheet name
    update_attendance(master_sheet_name, attendance_sheet_name, credentials_file)
