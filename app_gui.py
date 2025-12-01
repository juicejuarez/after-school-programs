import tkinter as tk
from tkinter import messagebox
import sqlite3

# Connect backend to frontend GUI
DB_NAME = "barriers.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def initialize_database():
    """Check if database tables exist, create them if not, and populate with data if empty."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if tables exist
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Programs'")
    if not cursor.fetchone():
        # Create tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ZipCodes (
                zip_code TEXT PRIMARY KEY,
                neighborhood_name TEXT,
                median_income INTEGER,
                population INTEGER,
                income_category TEXT
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Programs (
                program_id TEXT PRIMARY KEY,
                program_name TEXT NOT NULL,
                program_type TEXT,
                address TEXT,
                zip_code TEXT,
                monthly_cost INTEGER,
                website TEXT,
                FOREIGN KEY (zip_code) REFERENCES ZipCodes(zip_code)
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Enrollment (
                enrollment_id TEXT PRIMARY KEY,
                program_id TEXT NOT NULL,
                max_capacity TEXT,
                current_enrollment TEXT,
                FOREIGN KEY (program_id) REFERENCES Programs(program_id)
            );
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Reviews (
                review_id TEXT PRIMARY KEY,
                program_id TEXT NOT NULL,
                Google_rating REAL,
                reviews INTEGER,
                FOREIGN KEY (program_id) REFERENCES Programs(program_id)
            );
        """)
        conn.commit()
    
    # Check if data exists
    cursor.execute("SELECT COUNT(*) FROM Programs")
    program_count = cursor.fetchone()[0]
    
    if program_count == 0:
        # Insert zip codes
        zip_data = [
            ("78258", "Stone_Oak", 102000, 40000, "high"),
            ("78260", "Stone Oak", 112000, 25000, "high"),
            ("78220", "eastwood Village", 30000, 16000, "low"),
            ("78204", "Southtown", 34000, 37000, "low"),
            ("78203", "Denver Heights", 29000, 7000, "low"),
            ("78207", "southcentral SA", 40000, 22000, "low"),
            ("78226", "southwest side SA", 32000, 8000, "low")
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO ZipCodes (zip_code, neighborhood_name, median_income, population, income_category)
            VALUES (?, ?, ?, ?, ?)
        """, zip_data)
        
        # Insert programs
        program_data = [
            ("PRG001", "Code_ninjas", "Coding", "20322 Huebr, San Antonio, TX", "78258", 300, "Coding For Kids in"),
            ("PRG002", "ADC's best afterscho", "After School", "26108 Overlo, San Antonio, TX", "78260", 325, "The Best After Sch"),
            ("PRG003", "edQuisitive_montess", "Montessori", "22215 Wilde, San Antonio, TX", "78258", 155, "After School Prog"),
            ("PRG004", "IVY_kids ELC", "Childcare", "24278 Wilde, San Antonio, TX", "78258", None, "Preschool and Da"),
            ("PRG005", "Kin", "After School", "various, San Antonio, TX", "78258", 270, "Kids Involvement"),
            ("PRG006", "Kumon", "Tutoring", "19239 Stone, San Antonio, TX", "78258", 175, "After School Math"),
            ("PRG007", "Youth_Movement_art", "Arts/Athletics", "510 S. Braun, San Antonio, TX", "78203", None, "HOME | Youth Mo"),
            ("PRG008", "New_Kids_On_The_BI", "After School", "623 S WW W, San Antonio, TX", "78220", 140, "New Kids On The"),
            ("PRG009", "Boys_&_Girls_club", "After School", "123 Ralph Av, San Antonio, TX", "78204", 150, "https://begreatsa"),
            ("PRG010", "YMCA", "After School", "1213 lowa St, San Antonio, TX", "78203", 89, "After School | YM"),
            ("PRG011", "Chatolic Charities aft", "After School", "1801 w. Cesa, San Antonio, TX", "78207", 0, "After School Prog"),
            ("PRG012", "After School Chanller", "After School", "various, San Antonio, TX", "78226", 260, "After School Chal")
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO Programs (program_id, program_name, program_type, address, zip_code, monthly_cost, website)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, program_data)
        
        # Insert enrollment
        enrollment_data = [
            ("ENR001", "PRG001", "NO", "IMMEDIATELY"),
            ("ENR002", "PRG002", "NO", "IMMEDIATELY"),
            ("ENR003", "PRG003", "NO", "IMMEDIATELY"),
            ("ENR004", "PRG004", "NO", "IMMEDIATELY"),
            ("ENR005", "PRG005", "NO", "IMMEDIATELY"),
            ("ENR006", "PRG006", "NO", "IMMEDIATELY"),
            ("ENR007", "PRG007", "YES", "WAITLIST"),
            ("ENR008", "PRG008", "YES", "WAITLIST"),
            ("ENR009", "PRG009", "NO", "IMMEDIATELY"),
            ("ENR010", "PRG010", "NO", "IMMEDIATELY"),
            ("ENR011", "PRG011", "NO", "IMMEDIATELY"),
            ("ENR012", "PRG012", "NO", "IMMEDIATELY")
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO Enrollment (enrollment_id, program_id, max_capacity, current_enrollment)
            VALUES (?, ?, ?, ?)
        """, enrollment_data)
        
        # Insert reviews
        review_data = [
            ("REV001", "PRG001", 5.0, 63),
            ("REV002", "PRG002", 4.7, 43),
            ("REV003", "PRG003", 4.1, 13),
            ("REV004", "PRG004", 5.0, 6),
            ("REV005", "PRG005", 4.3, 9),
            ("REV006", "PRG006", 4.6, 16),
            ("REV007", "PRG007", 4.8, 4),
            ("REV008", "PRG008", 4.6, 10),
            ("REV009", "PRG009", 4.6, 94),
            ("REV010", "PRG010", 4.4, 447),
            ("REV011", "PRG011", 4.3, 255),
            ("REV012", "PRG012", None, None)
        ]
        cursor.executemany("""
            INSERT OR IGNORE INTO Reviews (review_id, program_id, Google_rating, reviews)
            VALUES (?, ?, ?, ?)
        """, review_data)
        
        conn.commit()
    
    conn.close()

# UI logic
def make_a_popup(popup_title, popup_instruction, field_labels, db_function):
    popup = tk.Tk()
    popup.title(popup_title)
    
    window_height = 150 + (len(field_labels) * 50)
    popup.geometry(f"600x{window_height}")
    
    tk.Label(popup, text=popup_instruction, font=("Arial", 12, "bold")).pack(pady=15)

    entry_widgets = []

    for label_text in field_labels:
        tk.Label(popup, text=label_text).pack()
        # Explicitly link the variable to the popup window
        entry_var = tk.StringVar(master=popup) 
        entry = tk.Entry(popup, width=60, textvariable=entry_var)
        entry.pack(pady=2)
        entry_widgets.append(entry_var)

    def on_save_click():
        # Get data and strip extra spaces immediately
        user_inputs = [e.get().strip() for e in entry_widgets]
        
        try:
            result_text = db_function(user_inputs)
            output_box.delete(1.0, tk.END)
            output_box.insert(tk.END, str(result_text))
            popup.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    save_button = tk.Button(popup, text="EXECUTE", bg="#e0e0e0", width=20, command=on_save_click)
    save_button.pack(pady=20)
    
    popup.mainloop()


# CRUD for Programs

def pressed_create_program():
    fields = ["Program ID", "Name", "Type", "Address", "Zip Code", "Cost", "Website"]
    
    def logic(vals):
        conn = get_connection()
        conn.execute("INSERT INTO Programs VALUES (?,?,?,?,?,?,?)", vals)
        conn.commit()
        conn.close()
        return f"Created Program: {vals[1]}"

    make_a_popup("CREATE PROGRAM", "Enter New Program Details:", fields, logic)

def pressed_read_programs():
    # Reads ALL programs
    conn = get_connection()
    cursor = conn.execute("SELECT program_id, program_name, monthly_cost, zip_code FROM Programs")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        result = "No programs found."
    else:
        result = "ALL PROGRAMS:\n" + "-"*30 + "\n"
        for row in rows:
            result += f"[{row[0]}] {row[1]} - ${row[2]} (Zip: {row[3]})\n"
    
    output_box.delete(1.0, tk.END)
    output_box.insert(tk.END, result)

def pressed_update_program():
    fields = ["Program ID to Update", "New Monthly Cost"]
    
    def logic(vals):
        conn = get_connection()
        conn.execute("UPDATE Programs SET monthly_cost = ? WHERE program_id = ?", (vals[1], vals[0]))
        conn.commit()
        conn.close()
        return f"Updated Program {vals[0]} cost to ${vals[1]}"

    make_a_popup("UPDATE PROGRAM", "Update Program Cost:", fields, logic)

def pressed_delete_program():
    fields = ["Program ID to Delete"]
    
    def logic(vals):
        conn = get_connection()
        conn.execute("DELETE FROM Programs WHERE program_id = ?", (vals[0],))
        conn.commit()
        conn.close()
        return f"Deleted Program {vals[0]}"

    make_a_popup("DELETE PROGRAM", "Delete Program Record:", fields, logic)


# CRUD for neighborhoods

def pressed_create_zipcode():
    # Fixed the list format here
    fields = ["Zip Code", "Neighborhood", "Median Income", "Population", "Income Category"]
    
    def logic(vals):
        conn = get_connection()
        conn.execute("INSERT INTO ZipCodes VALUES (?,?,?,?,?)", vals)
        conn.commit()
        conn.close()
        return f"Created Zip Code: {vals[0]}"

    make_a_popup("CREATE ZIP", "Enter New Neighborhood Details:", fields, logic)

def pressed_read_zipcodes():
    conn = get_connection()
    cursor = conn.execute("SELECT * FROM ZipCodes")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        result = "No zip codes found."
    else:
        result = "ALL NEIGHBORHOODS:\n" + "-"*30 + "\n"
        for row in rows:
            result += f"Zip: {row[0]} | {row[1]} | Pop: {row[3]} | {row[4]} Income\n"
    
    output_box.delete(1.0, tk.END)
    output_box.insert(tk.END, result)

def pressed_update_zipcode():
    fields = ["Zip Code to Update", "New Population Count"]
    
    def logic(vals):
        conn = get_connection()
        conn.execute("UPDATE ZipCodes SET population = ? WHERE zip_code = ?", (vals[1], vals[0]))
        conn.commit()
        conn.close()
        return f"Updated Population for Zip {vals[0]} to {vals[1]}"

    make_a_popup("UPDATE ZIP", "Update Neighborhood Population:", fields, logic)

def pressed_delete_zipcode():
    fields = ["Zip Code to Delete"]
    
    def logic(vals):
        conn = get_connection()
        # Note: This will fail if Programs still exist in this Zip Code due to Foreign Keys
        try:
            conn.execute("DELETE FROM ZipCodes WHERE zip_code = ?", (vals[0],))
            conn.commit()
            conn.close()
            return f"Deleted Zip Code {vals[0]}"
        except sqlite3.IntegrityError:
            return "Error: Cannot delete this Zip Code because Programs are still linked to it.\nDelete the Programs first."

    make_a_popup("DELETE ZIP", "Delete Neighborhood Record:", fields, logic)


# Queries

def query_income_barrier():
    fields = ["Enter Income Level ('high' or 'low')"]
    def logic(vals):
        search_term = vals[0].strip().lower()
        conn = get_connection()
        sql = """SELECT p.program_name, p.monthly_cost, z.income_category 
                 FROM Programs p JOIN ZipCodes z ON TRIM(p.zip_code) = TRIM(z.zip_code) 
                 WHERE LOWER(TRIM(z.income_category)) = ?"""
        cursor = conn.execute(sql, (search_term,))
        rows = cursor.fetchall()
        conn.close()
        if not rows: return f"No results for '{search_term}'."
        return "INCOME ANALYSIS RESULTS:\n" + "\n".join([f"{r[0]} (${r[1]}) - {r[2]}" for r in rows])
    make_a_popup("INCOME BARRIER", "Find Programs by Area Income:", fields, logic)
    
def query_budget_limit():
    fields = ["Max Monthly Budget ($)"]
    def logic(vals):
        conn = get_connection()
        budget = vals[0].strip()
        sql = "SELECT program_name, monthly_cost FROM Programs WHERE monthly_cost <= ?"
        cursor = conn.execute(sql, (budget,))
        rows = cursor.fetchall()
        conn.close()
        if not rows: return "No programs found within this budget."
        return "BUDGET SEARCH RESULTS:\n" + "\n".join([f"{r[0]} - ${r[1]}" for r in rows])
    make_a_popup("BUDGET SEARCH", "Find Affordable Programs:", fields, logic)

def query_quality_ratings():
    fields = ["Minimum Star Rating (1-5)"]
    def logic(vals):
        conn = get_connection()
        sql = """SELECT p.program_name, r.Google_rating FROM Programs p 
                 JOIN Reviews r ON p.program_id = r.program_id 
                 WHERE r.Google_rating >= CAST(? AS REAL)"""
        cursor = conn.execute(sql, (vals[0],))
        rows = cursor.fetchall()
        conn.close()
        if not rows: return "No programs found with this rating."
        return "HIGH QUALITY RESULTS:\n" + "\n".join([f"{r[0]} - {r[1]} Stars" for r in rows])
    make_a_popup("QUALITY FILTER", "Search by Rating:", fields, logic)

def query_waitlist_status():
    fields = ["Check Status (IMMEDIATELY or WAITLIST)"]
    def logic(vals):
        search_term = vals[0].strip().upper()
        conn = get_connection()
        sql = """SELECT p.program_name, e.current_enrollment FROM Enrollment e 
                 JOIN Programs p ON e.program_id = p.program_id 
                 WHERE UPPER(e.current_enrollment) = ?"""
        cursor = conn.execute(sql, (search_term,))
        rows = cursor.fetchall()
        conn.close()
        if not rows: return f"No programs found with status '{search_term}'"
        return "AVAILABILITY RESULTS:\n" + "\n".join([f"{r[0]} is {r[1]}" for r in rows])
    make_a_popup("WAITLIST CHECK", "Check Program Availability:", fields, logic)

def query_zip_search():
    fields = ["Enter Zip Code"]
    def logic(vals):
        zip_search = vals[0].strip()
        conn = get_connection()
        sql = "SELECT program_name, address FROM Programs WHERE TRIM(zip_code) = ?"
        cursor = conn.execute(sql, (zip_search,))
        rows = cursor.fetchall()
        conn.close()
        if not rows: return f"No programs found in Zip Code {zip_search}"
        return "GEOGRAPHIC RESULTS:\n" + "\n".join([f"{r[0]} at {r[1]}" for r in rows])
    make_a_popup("GEO SEARCH", "Search Programs by Location:", fields, logic)


# Window Layout

window = tk.Tk()
window.title("BREAKING BARRIERS: DATABASE PROJECT")
window.geometry("1000x700")

# Initialize database on startup (creates tables and populates data if needed)
initialize_database()

tk.Label(window, text="BREAKING BARRIERS DATABASE SYSTEM", font=("Arial", 18, "bold")).place(x=20, y=10)

# Manage Programs
tk.Label(window, text="MANAGE PROGRAMS", font=("Arial", 10, "bold"), fg="blue").place(x=20, y=50)
tk.Button(window, text="CREATE (Add Program)", width=30, command=pressed_create_program).place(x=20, y=80)
tk.Button(window, text="READ (View All Programs)", width=30, command=pressed_read_programs).place(x=20, y=110)
tk.Button(window, text="UPDATE (Modify Cost)", width=30, command=pressed_update_program).place(x=20, y=140)
tk.Button(window, text="DELETE (Remove Program)", width=30, command=pressed_delete_program).place(x=20, y=170)

# Manage Zipcodes
tk.Label(window, text="MANAGE ZIPCODES", font=("Arial", 10, "bold"), fg="green").place(x=20, y=210)
tk.Button(window, text="CREATE (Add Zip Code)", width=30, command=pressed_create_zipcode).place(x=20, y=240)
tk.Button(window, text="READ (View All Zips)", width=30, command=pressed_read_zipcodes).place(x=20, y=270)
tk.Button(window, text="UPDATE (Modify Population)", width=30, command=pressed_update_zipcode).place(x=20, y=300)
tk.Button(window, text="DELETE (Remove Zip)", width=30, command=pressed_delete_zipcode).place(x=20, y=330)

# Manage Queries
tk.Label(window, text="ANALYTICAL QUERIES", font=("Arial", 10, "bold"), fg="red").place(x=20, y=370)
tk.Button(window, text="1. Income Barrier Analysis", width=30, command=query_income_barrier).place(x=20, y=400)
tk.Button(window, text="2. Budget Search", width=30, command=query_budget_limit).place(x=20, y=430)
tk.Button(window, text="3. Quality/Ratings Filter", width=30, command=query_quality_ratings).place(x=20, y=460)
tk.Button(window, text="4. Waitlist Availability Check", width=30, command=query_waitlist_status).place(x=20, y=490)
tk.Button(window, text="5. Geographic Search", width=30, command=query_zip_search).place(x=20, y=520)

# Output box
tk.Label(window, text="DATABASE RESULTS:", font=("Arial", 10, "bold")).place(x=300, y=50)
output_box = tk.Text(window, width=80, height=35, bg="#f0f0f0", borderwidth=2, relief="sunken")
output_box.place(x=300, y=80)

window.mainloop()