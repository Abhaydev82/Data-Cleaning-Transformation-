import pandas as pd
import re
import os

# Configuration
INPUT_FILE = "dirty_leads.csv"
OUTPUT_CLEAN = "clean_leads_crm_ready.csv"
OUTPUT_REJECTED = "audit_log_rejected.csv"

# Email Regex (Strict)
EMAIL_PATTERN = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}$'

def clean_name(name):
    """
    Standardizes name: strips whitespace and converts to Title Case.
    Handles non-string inputs gracefully.
    """
    if pd.isna(name) or name == "":
        return "Unknown"
    # Normalize whitespace: split() removes all whitespace runs, then join with single space
    return " ".join(str(name).strip().split()).title()

def validate_email(email):
    """
    Validates email against regex pattern. 
    Returns True if valid, False otherwise.
    """
    if pd.isna(email):
        return False
    return bool(re.match(EMAIL_PATTERN, str(email).strip()))

def clean_phone(phone):
    """
    Standardizes phone numbers to XXX-XXX-XXXX format.
    Removes all non-numeric characters.
    """
    if pd.isna(phone):
        return "Unknown"
    
    # Keep only digits
    digits = re.sub(r'\D', '', str(phone))
    
    # Handle lengths
    if len(digits) == 10:
        return f"{digits[:3]}-{digits[3:6]}-{digits[6:]}"
    elif len(digits) == 11 and digits.startswith('1'): # Handle +1 country code
        return f"{digits[1:4]}-{digits[4:7]}-{digits[7:]}"
    else:
        return "Invalid Format" # Or keep original if you prefer, but mark as invalid

def run_pipeline():
    print("--- Starting CRM Data Hygiene Pipeline ---")
    
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found. Please run dummy_data_generator.py first.")
        return

    # 1. Load Data
    try:
        df = pd.read_csv(INPUT_FILE)
        initial_count = len(df)
        print(f"Loaded {initial_count} rows from {INPUT_FILE}")
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    # 2. Name Standardization
    print("Standardizing Names...")
    df['Cleaned Name'] = df['Full Name'].apply(clean_name)

    # 2b. Phone Standardization (New)
    print("Standardizing Phones...")
    df['Phone'] = df['Phone'].apply(clean_phone)

    # 3. Email Validation
    print("Validating Emails...")
    df['email_valid'] = df['Email Address'].apply(validate_email)
    
    # 4. Date Validation Logic
    print("Validating Dates...")
    # Convert cols to datetime
    date_cols = ['DOB', 'Joining Date', 'Leaving Date']
    for col in date_cols:
        df[col] = pd.to_datetime(df[col], errors='coerce')

    def validate_dates(row):
        # Rule 1: Joined Date > DOB (approx 18 years, simplistically just >)
        if pd.notna(row['Joining Date']) and pd.notna(row['DOB']):
            if row['Joining Date'] <= row['DOB']:
                return False
        
        # Rule 2: Leaving Date > Joining Date (if leaving date exists)
        if pd.notna(row['Leaving Date']) and pd.notna(row['Joining Date']):
            if row['Leaving Date'] <= row['Joining Date']:
                return False
        
        return True

    df['dates_valid'] = df.apply(validate_dates, axis=1)

    # Combine valid checks
    df['is_valid'] = df['email_valid'] & df['dates_valid']

    # Split into Valid and Rejected
    valid_leads = df[df['is_valid'] == True].copy()
    rejected_leads = df[df['is_valid'] == False].copy()
    
    print(f"Valid Rows: {len(valid_leads)} | Rejected Rows: {len(rejected_leads)}")
    print(f"  - Invalid Emails: {len(df[~df['email_valid']])}")
    print(f"  - Invalid Dates: {len(df[~df['dates_valid']])}")

    # 4. Deduplication
    print("Deduplicating Valid Leads...")
    before_dedup = len(valid_leads)
    valid_leads = valid_leads.drop_duplicates(subset=['Email Address'], keep='first')
    duplicates_removed = before_dedup - len(valid_leads)
    print(f"Duplicates Removed: {duplicates_removed}")

    # 5. Final Filtering & Export
    clean_columns = [
        'Cleaned Name', 'Email Address', 'Phone', 'Company',
        'Job Title', 'Location', 'Lead Source', 
        'DOB', 'Joining Date', 'Leaving Date'
    ]
    
    # Create final dataframe for export
    final_crm_df = valid_leads[clean_columns].rename(columns={'Cleaned Name': 'Full Name'})
    
    # Save Clean Data
    final_crm_df.to_csv(OUTPUT_CLEAN, index=False)
    
    # Save Rejected Data
    rejected_leads.to_csv(OUTPUT_REJECTED, index=False)

    # 6. Summary Report
    print("\n--- Pipeline Summary ---")
    print(f"Total Rows Processed: {initial_count}")
    print(f"Valid Leads (Ready):  {len(valid_leads)}")
    print(f"Rejected Rows:        {len(rejected_leads)}")
    print(f"Files Generated:")
    print(f"  - {OUTPUT_CLEAN}")
    print(f"  - {OUTPUT_REJECTED}")
    print("------------------------")

if __name__ == "__main__":
    run_pipeline()
