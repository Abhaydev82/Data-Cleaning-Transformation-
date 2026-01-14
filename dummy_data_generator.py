import csv
import random
import os
from datetime import datetime, timedelta

# Expanded Name Arrays (60+ entries each)
first_names = [
    "John", "Sarah", "Mike", "Emily", "David", "Jessica", "Robert", "Lisa",
    "James", "Mary", "Michael", "Patricia", "William", "Jennifer", "David", "Linda",
    "Richard", "Elizabeth", "Joseph", "Barbara", "Thomas", "Susan", "Charles", "Jessica",
    "Christopher", "Sarah", "Daniel", "Karen", "Matthew", "Nancy", "Anthony", "Lisa",
    "Mark", "Margaret", "Donald", "Betty", "Steven", "Sandra", "Paul", "Ashley",
    "Andrew", "Dorothy", "Joshua", "Kimberly", "Kenneth", "Emily", "Kevin", "Donna",
    "Brian", "Michelle", "George", "Carol", "Edward", "Amanda", "Ronald", "Melissa",
    "Timothy", "Deborah", "Jason", "Stephanie", "Jeffrey", "Rebecca", "Ryan", "Sharon",
    "Jacob", "Laura", "Gary", "Cynthia", "Nicholas", "Kathleen", "Eric", "Amy",
    "Jonathan", "Shirley", "Stephen", "Angela", "Larry", "Helen", "Justin", "Anna",
    "Scott", "Brenda", "Brandon", "Pamela", "Benjamin", "Nicole", "Samuel", "Emma",
    "Gregory", "Samantha", "Frank", "Katherine", "Alexander", "Christine", "Raymond", "Debra",
    "Patrick", "Rachel", "Jack", "Catherine", "Dennis", "Carolyn", "Jerry", "Janet",
    "Tyler", "Ruth", "Aaron", "Maria", "Jose", "Heather", "Adam", "Diane",
    "Henry", "Virginia", "Nathan", "Julie", "Douglas", "Joyce", "Zachary", "Victoria",
    "Peter", "Olivia", "Kyle", "Kelly", "Walter", "Christina", "Ethan", "Lauren",
    "Jeremy", "Joan", "Harold", "Evelyn", "Keith", "Judith", "Christian", "Megan",
    "Roger", "Cheryl", "Noah", "Andrea", "Gerald", "Hannah", "Carl", "Martha",
    "Terry", "Jacqueline", "Sean", "Frances", "Austin", "Gloria", "Arthur", "Ann"
]

last_names = [
    "Doe", "Smith", "Ross", "Jones", "Brown", "Miller", "Wilson", "Taylor",
    "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin", "Thompson", "Garcia",
    "Martinez", "Robinson", "Clark", "Rodriguez", "Lewis", "Lee", "Walker", "Hall",
    "Allen", "Young", "Hernandez", "King", "Wright", "Lopez", "Hill", "Scott",
    "Green", "Adams", "Baker", "Gonzalez", "Nelson", "Carter", "Mitchell", "Perez",
    "Roberts", "Turner", "Phillips", "Campbell", "Parker", "Evans", "Edwards", "Collins",
    "Stewart", "Sanchez", "Morris", "Rogers", "Reed", "Cook", "Morgan", "Bell",
    "Murphy", "Bailey", "Rivera", "Cooper", "Richardson", "Cox", "Howard", "Ward",
    "Torres", "Peterson", "Gray", "Ramirez", "James", "Watson", "Brooks", "Kelly",
    "Sanders", "Price", "Bennett", "Wood", "Barnes", "Ross", "Henderson", "Coleman",
    "Jenkins", "Perry", "Powell", "Long", "Patterson", "Hughes", "Flores", "Washington",
    "Butler", "Simmons", "Foster", "Gonzales", "Bryant", "Alexander", "Russell", "Griffin",
    "Diaz", "Hayes", "Myers", "Ford", "Hamilton", "Graham", "Sullivan", "Wallace",
    "Woods", "Cole", "West", "Jordan", "Owens", "Reynolds", "Fisher", "Ellis",
    "Harrison", "Gibson", "Mcdonald", "Cruz", "Marshall", "Ortiz", "Gomez", "Murray",
    "Freeman", "Wells", "Webb", "Simpson", "Stevens", "Tucker", "Porter", "Hunter",
    "Hicks", "Crawford", "Henry", "Boyd", "Mason", "Morales", "Kennedy", "Warren",
    "Dixon", "Ramos", "Reyes", "Burns", "Gordon", "Shaw", "Holmes", "Rice"
]

prefixes = ["Mr.", "Mrs.", "Dr.", "Prof.", "Ms."]
suffixes = ["Jr.", "Sr.", "III", "PhD", "MD"]

companies = [
    "Acme Corp", "Globex Inc.", "Initech LLC", "Umbrella Corp", "Stark Industries",
    "Wayne Ent.", "Cyberdyne Sys", "Massive Dynamic", "Hooli", "Pied Piper",
    "Soylent Corp", "Tyrell Corp", "Yoyodyne", "Virtucon", "MomCorp"
]
domains = ["gmail.com", "yahoo.com", "outlook.com", "company.com", "tech.co", "biz.net"]

job_titles = ["Sales Rep", "Engineer", "Manager", "Director", "VP", "CEO", "Consultant", "Analyst", "Developer", "HR Specialist"]
locations = ["New York", "London", "San Francisco", "Berlin", "Tokyo", "Sydney", "Toronto", "Paris", "Singapore", "Mumbai"]
lead_sources = ["Web", "Conference", "Referral", "Cold Call", "LinkedIn", "Advertisement", "Partner"]

def introduce_typo(text, probability=0.1):
    if random.random() > probability: return text
    text = list(text)
    if not text: return ""
    idx = random.randint(0, len(text) - 1)
    choice = random.choice(['swap', 'delete', 'replace'])
    try:
        if choice == 'swap' and idx < len(text) - 1:
            text[idx], text[idx+1] = text[idx+1], text[idx]
        elif choice == 'delete':
            del text[idx]
        elif choice == 'replace':
            text[idx] = random.choice('abcdefghijklmnopqrstuvwxyz')
    except IndexError: pass
    return "".join(text)

def random_date(start_year, end_year):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))

def generate_dirty_data(filename="dirty_leads.csv", num_rows=10000):
    print(f"Generating complex data with 60+ names and Dates to {os.path.abspath(filename)}")
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([
            "Full Name", "Email Address", "Phone", "Company", 
            "Job Title", "Location", "Lead Source", 
            "DOB", "Joining Date", "Leaving Date"
        ])

        generated_emails = []

        for _ in range(num_rows):
            # 1. Names
            fname = random.choice(first_names)
            lname = random.choice(last_names)
            
            format_choice = random.random()
            if format_choice < 0.1: full_name = f"{random.choice(prefixes)} {fname} {lname}"
            elif format_choice < 0.2: full_name = f"{fname} {lname}, {random.choice(suffixes)}"
            elif format_choice < 0.3: full_name = f"{fname} {lname}".upper()
            elif format_choice < 0.4: full_name = f"{fname} {lname}".lower()
            elif format_choice < 0.5: full_name = f"  {fname}   {lname}  "
            else: full_name = f"{fname} {lname}"

            # 2. Emails
            clean_fname = fname.lower().replace(' ', '').replace("'", "")
            clean_lname = lname.lower().replace(' ', '').replace("'", "")
            email_type = random.random()
            if email_type < 0.05: email = f"{clean_fname}.{clean_lname}gmail.com"
            elif email_type < 0.10: email = f"{clean_fname}@{clean_lname}.c"
            elif email_type < 0.15: email = f"{clean_fname}@{clean_lname},com"
            elif email_type < 0.20: email = f"{clean_fname} @ {clean_lname}.com"
            else:
                email = f"{clean_fname}.{clean_lname}@{random.choice(domains)}"
                # typo in valid emails
                email = introduce_typo(email, probability=0.05)

            if generated_emails and random.random() < 0.15: email = random.choice(generated_emails)
            else: generated_emails.append(email)

            # 3. Other fields
            if random.random() < 0.1: phone = ""
            else: phone = random.choice(["555-1979 - 3456 ", "(555) 555-0199", "+1-555-0199", "5550199"])
            
            company = random.choice(companies) if random.random() > 0.05 else ""
            job = random.choice(job_titles)
            loc = random.choice(locations)
            source = random.choice(lead_sources)

            # 4. Dates Logic
            dob = random_date(1970, 2000)
            
            # Join date must be at least 18 years after DOB
            join_min_year = dob.year + 18
            join_date = random_date(join_min_year, 2023)
            
            # Leave date must be after join date (or empty)
            if random.random() < 0.3: # 30% have left
                days_employed = random.randint(30, 2000)
                leave_date = join_date + timedelta(days=days_employed)
                if leave_date > datetime.now():
                    leave_date = ""
                else:
                    leave_date = leave_date.strftime("%Y-%m-%d")
            else:
                leave_date = ""

            # INTRODUCE LOGICAL ERRORS
            # 5% chance joining date is BEFORE DOB
            if random.random() < 0.05:
                join_date = dob - timedelta(days=random.randint(100, 1000))

            writer.writerow([
                full_name, email, phone, company, 
                job, loc, source, 
                dob.strftime("%Y-%m-%d"), join_date.strftime("%Y-%m-%d"), leave_date
            ])
    
    print(f"Generated {num_rows} rows in {filename}")

if __name__ == "__main__":
    generate_dirty_data()
