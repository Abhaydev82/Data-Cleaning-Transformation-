import os
import re
import random
import string
import pandas as pd
import pdfplumber
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import time

# --- Configuration ---
INVOICE_FOLDER = "invoices_to_process"
OUTPUT_FILE = "Monthly_Report.csv"
NUM_TEST_INVOICES = 50  # Set to 8000 for large-scale testing

def generate_subtle_noise():
    """Generates random noise text to test regex robustness."""
    noise_type = random.choice(['text', 'number', 'code'])
    if noise_type == 'text':
        return ''.join(random.choices(string.ascii_letters, k=random.randint(5, 15)))
    elif noise_type == 'number':
        return str(random.randint(1000, 99999))
    else:
        return f"REF-{random.randint(100, 999)}"

def generate_dummy_invoices(folder_path, count=10):
    """
    Generates dummy PDF invoices with randomized layouts and data.
    """
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
    
    print(f"Generating {count} dummy invoices in '{folder_path}'...")
    
    for i in range(1, count + 1):
        filename = os.path.join(folder_path, f"invoice_{i}_{int(time.time())}.pdf")
        c = canvas.Canvas(filename, pagesize=letter)
        width, height = letter
        
        # Randomize Data
        inv_num = f"Inv-{random.randint(10000, 99999)}"
        # Randomize Date Format
        date_obj = f"{random.randint(1, 12):02d}/{random.randint(1, 28):02d}/{random.randint(2020, 2024)}"
        if random.random() > 0.5:
            # Sometimes use different format like YYYY-MM-DD
            date_obj = f"{random.randint(2020, 2024)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
            
        amount = round(random.uniform(100.00, 5000.00), 2)
        amount_str = f"${amount:,.2f}"
        
        # Randomize Layout (Offset positions)
        y_offset = random.randint(-50, 50)
        
        # Header
        c.setFont("Helvetica-Bold", 20)
        c.drawString(50, 750 + y_offset, "Vendor Services Inc.")
        
        c.setFont("Helvetica", 12)
        
        # Add some noise lines
        for _ in range(3):
            noise_y = random.randint(200, 600)
            c.drawString(random.randint(50, 400), noise_y, f"Note: {generate_subtle_noise()}")

        # Invoice Number - vary the label
        inv_label = random.choice(["Invoice Number:", "Inv #:", "Reference No:", "Bill ID:"])
        c.drawString(50, 700 + y_offset, f"{inv_label} {inv_num}")
        
        # Date - vary the label
        date_label = random.choice(["Date:", "Invoice Date:", "Created:"])
        c.drawString(400, 700 + y_offset, f"{date_label} {date_obj}")
        
        # Line Items (Just for visual clutter)
        c.line(50, 650 + y_offset, 550, 650 + y_offset)
        c.drawString(50, 630 + y_offset, "Description")
        c.drawString(450, 630 + y_offset, "Amount")
        c.line(50, 620 + y_offset, 550, 620 + y_offset)
        
        c.drawString(50, 600 + y_offset, "Service Charge")
        c.drawString(450, 600 + y_offset, amount_str)
        
        # Total - Crucial field
        # Sometimes put subtotal before total to confuse simple regex
        c.drawString(350, 150, "Subtotal:")
        c.drawString(450, 150, amount_str)
        
        c.setFont("Helvetica-Bold", 14)
        c.drawString(350, 120, "Total:")
        c.drawString(450, 120, amount_str)
        
        c.save()
    
    print("Generation complete.")

def extract_invoice_data(pdf_path):
    """
    Extracts Invoice Number, Date, and Total Amount from a single PDF.
    Returns a dictionary or None if extraction fails.
    """
    data = {
        "filename": os.path.basename(pdf_path),
        "invoice_number": None,
        "date": None,
        "total_amount": None
    }
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            # Assuming data is on the first page
            page = pdf.pages[0]
            text = page.extract_text()
            
            if not text:
                return data # Return empty if no text found

            # --- Robust Regex Extraction ---
            
            # Invoice Number: Look for Inv, No, #, Ref followed by digits
            # Case insensitive, handles various separators
            inv_match = re.search(r"(?:Inv(?:oice)?\.?|No\.?|#|Ref(?:erence)?)\s*[:#-]?\s*([A-Za-z0-9-]+)", text, re.IGNORECASE)
            if inv_match:
                data["invoice_number"] = inv_match.group(1)

            # Date: Look for patterns like MM/DD/YYYY, YYYY-MM-DD
            # Using a simplified robust pattern
            date_match = re.search(r"(\d{1,4}[-/]\d{1,2}[-/]\d{1,4})", text)
            if date_match:
                data["date"] = date_match.group(1)

            # Total Amount: Look for "Total" followed by currency-like number
            # Needs to handle whitespace and optional currency symbols
            # Captures 1,234.56 or 1234.56
            amount_match = re.search(r"Total\s*[:]?\s*\$?\s*([\d,]+\.?\d{2})", text, re.IGNORECASE)
            if amount_match:
                data["total_amount"] = amount_match.group(1)
                
    except Exception as e:
        print(f"Error processing {pdf_path}: {e}")
        return None

    return data

def batch_process_invoices(input_folder, output_excel):
    """
    Iterates through PDF files in the input folder, extracts data, 
    and saves to an Excel file.
    """
    all_data = []
    
    if not os.path.exists(input_folder):
        print(f"Error: Folder '{input_folder}' does not exist.")
        return

    files = [f for f in os.listdir(input_folder) if f.lower().endswith('.pdf')]
    total_files = len(files)
    print(f"Found {total_files} PDF files to process.")
    
    for idx, filename in enumerate(files):
        pdf_path = os.path.join(input_folder, filename)
        
        # Periodic status update for large batches
        if idx % 100 == 0:
            print(f"Processing file {idx + 1}/{total_files}...")
            
        extracted_data = extract_invoice_data(pdf_path)
        
        if extracted_data:
            all_data.append(extracted_data)
        else:
            print(f"Skipping corrupt or unreadable file: {filename}")

    if all_data:
        df = pd.DataFrame(all_data)
        
        # Cleanup data (optional)
        # Convert amount to float for cleaner Excel
        # Remove '$' and ',' then convert
        if 'total_amount' in df.columns:
             df['total_amount'] = df['total_amount'].astype(str).str.replace(r'[$,]', '', regex=True)
             df['total_amount'] = pd.to_numeric(df['total_amount'], errors='coerce')


        df.to_csv(output_excel, index=False)
        print(f"Success! Report saved to '{output_excel}'. Processed {len(df)} invoices.")
    else:
        print("No data extracted. Verify PDF contents or regex patterns.")

def main():
    # 1. Generate Dummy Data (for testing demonstration)
    # Check if folder is empty or non-existent to decide whether to generate
    if not os.path.exists(INVOICE_FOLDER) or not os.listdir(INVOICE_FOLDER):
        print("Generating test data...")
        generate_dummy_invoices(INVOICE_FOLDER, count=NUM_TEST_INVOICES)
    else:
        print(f"Using existing files in '{INVOICE_FOLDER}'")

    # 2. Process Data
    print("Starting Batch Processing...")
    start_time = time.time()
    batch_process_invoices(INVOICE_FOLDER, OUTPUT_FILE)
    end_time = time.time()
    
    print(f"Job finished in {end_time - start_time:.2f} seconds.")

if __name__ == "__main__":
    main()
