import pdfplumber
import json
import os
from pydantic import BaseModel, Field

# 1. THE SCHEMA
class CompanyFinancials(BaseModel):
    filename: str
    document_type: str = None
    cin: str = None
    company_name: str = None
    address: str = None
    email: str = None
    financial_year_end: str = None
    turnover: float = 0.0
    net_worth: float = 0.0

# 2. THE GEOMETRIC ENGINE
class SpatialExtractor:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.data = CompanyFinancials(filename=os.path.basename(pdf_path))

    def _parse_float(self, text):
        """Converts currency text (e.g., '(212,752,082)') to float."""
        if not text: return 0.0
        # Clean string
        clean = text.replace(",", "").replace(" ", "")
        # Handle negative in parenthesis/accounting format
        if "(" in clean and ")" in clean:
            clean = "-" + clean.replace("(", "").replace(")", "")
        try:
            return float(clean)
        except ValueError:
            return 0.0

    def _clean_text(self, text):
        if not text:
            return None
        return text.strip()

    def _get_value_below_label(self, page, label_text, search_depth=150, search_width=450):
        words = page.extract_words()
        label_bbox = None
        
        # 1. Find the label
        for i in range(len(words) - 1):
            phrase = words[i]['text'] + " " + words[i+1]['text']
            if label_text.lower() in phrase.lower():
                label_bbox = (words[i]['x0'], words[i]['top'], words[i+1]['x1'], words[i+1]['bottom'])
                break
        
        if not label_bbox: return 0.0

        # 2. Define strict search zone
        lbl_x0, lbl_top, lbl_x1, lbl_bottom = label_bbox
        
        candidates = []
        for word in words:
            # Check if word is below label
            if word['top'] > lbl_bottom and word['top'] < (lbl_bottom + search_depth):
                # Check horizontal alignment
                if word['x0'] < (lbl_x0 + search_width):
                     if any(c.isdigit() for c in word['text']):
                         val = self._parse_float(word['text'])
                         candidates.append(val)

        if not candidates: return 0.0

        # 3. MAX VALUE STRATEGY (The Winning Logic)
        # We grab the number with the largest absolute value.
        # This ignores "0", page numbers, and dates, and finds the Money.
        return max(candidates, key=abs)

    def process(self):
        with pdfplumber.open(self.pdf_path) as pdf:
            # --- PAGE 1 Extraction (Identity) ---
            page1 = pdf.pages[0]
            text = page1.extract_text()
            
            # Document Type
            if "Form No. MGT-7A" in text:
                self.data.document_type = "Form No. MGT-7A"
            elif "Form No. MGT-7" in text:
                self.data.document_type = "Form No. MGT-7"

            # CIN: Usually top left, scan words
            words = page1.extract_words()
            for w in words:
                # Basic validation: starts with U/L/V, length 21
                if len(w['text']) == 21 and w['text'][0].upper() in ['U', 'L', 'V'] and any(c.isdigit() for c in w['text']):
                    self.data.cin = w['text']
                    break
            
            # Name and Address from Table (Field extraction from p1.py logic)
            tables = page1.extract_tables()
            if tables:
                first_table = tables[0]
                # Usually col index 2 has the values
                target_col_index = 2 
                for row in first_table:
                    if not row or len(row) < 3:
                        continue
                    
                    header_cell = self._clean_text(row[0])
                    if not header_cell:
                        continue
                    
                    if "Name of the company" in header_cell:
                        self.data.company_name = self._clean_text(row[target_col_index])

                    if "Registered office address" in header_cell:
                        self.data.address = self._clean_text(row[target_col_index])

            # Email
            # Look for "e-mail ID of the company"
            email_phrase = "e-mail ID of the company"
            if email_phrase in text:
                idx = text.find(email_phrase)
                if idx != -1:
                    sub_text = text[idx + len(email_phrase):]
                    for token in sub_text.split():
                        if "@" in token:
                            self.data.email = token.rstrip('.')
                            break

            # Financial Year End
            # Strategy: Find "To date", then look for date format DD/MM/YYYY
            if "To date" in text:
                parts = text.split("To date")
                for part in parts[1:]:
                    sub_tokens = part.split()
                    for token in sub_tokens[:10]:
                        token = token.strip("()")
                        if len(token) == 10 and token[2] == '/' and token[5] == '/':
                             day, month, year = token.split('/')
                             if day.isdigit() and month.isdigit() and year.isdigit():
                                logic_year = token
                                self.data.financial_year_end = logic_year
                                break
                    if self.data.financial_year_end:
                        break

            # --- FINANCIALS (Usually Section V) ---
            # We scan ALL pages because Section V location varies
            for page in pdf.pages:
                text = page.extract_text() or ""
                if "Turnover and net worth" in text or "V. Turnover" in text or "Net worth of the Company" in text:
                    
                    # Search Spatially for Turnover
                    val_t = self._get_value_below_label(page, "Turnover")
                    if val_t: self.data.turnover = val_t
                    
                    # Search Spatially for Net Worth
                    val_n = self._get_value_below_label(page, "Net worth")
                    if val_n: self.data.net_worth = val_n
                    
                    if self.data.turnover != 0 or self.data.net_worth != 0:
                        break

        return self.data.model_dump()

# 3. RUNNER
# 3. RUNNER
import sys
import glob

if __name__ == "__main__":
    # Determine input path (default to current directory)
    input_path = sys.argv[1] if len(sys.argv) > 1 else "."
    
    pdf_files = []
    if os.path.isfile(input_path):
        pdf_files = [input_path]
    elif os.path.isdir(input_path):
        pdf_files = glob.glob(os.path.join(input_path, "*.pdf"))
    
    if not pdf_files:
        print("No PDF files found.")
        sys.exit(0)

    results = []
    print(f"Found {len(pdf_files)} PDF files. Processing...")

    for pdf_file in pdf_files:
        print(f"Processing: {os.path.basename(pdf_file)}")
        try:
            extractor = SpatialExtractor(pdf_file)
            result = extractor.process()
            results.append(result)
        except Exception as e:
            print(f"Error processing {pdf_file}: {e}")
            # Append error entry or skip? Let's append partial error for tracking
            results.append({"filename": os.path.basename(pdf_file), "error": str(e)})

    # Save to output.json
    output_filename = "output.json"
    with open(output_filename, "w") as f:
        json.dump(results, f, indent=4)
    
    print(f"\nExtraction complete. Results saved to {output_filename}")
        