import spacy
import mysql.connector
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# --- Load NLP Model ---
try:
    # Using the medium model for better accuracy
    nlp = spacy.load("en_core_web_md")
    
    # Add a custom rule to ensure "Amria" is always a PERSON
    if "span_ruler" not in nlp.pipe_names:
        ruler = nlp.add_pipe("span_ruler", before="ner")
        patterns = [{"label": "PERSON", "pattern": " "}]
        ruler.add_patterns(patterns)
        
except Exception as e:
    print(f"Error loading SpaCy model: {e}")

# --- MySQL Connection ---
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Root@1995",
        database="extraction",
        auth_plugin='mysql_native_password' 
    )
    cursor = conn.cursor()

    # Create table if it doesn't exist
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS entities (
        id INT AUTO_INCREMENT PRIMARY KEY,
        text TEXT,
        entity TEXT,
        label VARCHAR(100)
    )
    """)
    conn.commit()
except mysql.connector.Error as err:
    root_temp = tk.Tk()
    root_temp.withdraw()
    messagebox.showerror("Database Error", f"MySQL Error: {err}")
    root_temp.destroy()
    exit()

# --- Functions ---

def extract_entities():
    text = text_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showwarning("Warning", "Enter some text!")
        return

    doc = nlp(text)
    output_box.delete("1.0", tk.END)

    if not doc.ents:
        output_box.insert(tk.END, "No entities found in the text.")
        return

    for ent in doc.ents:
        query = "INSERT INTO entities (text, entity, label) VALUES (%s, %s, %s)"
        values = (text, ent.text, ent.label_)
        cursor.execute(query, values)
        output_box.insert(tk.END, f"{ent.text}  ➜  {ent.label_}\n")

    conn.commit() 
    messagebox.showinfo("Success", "Entities extracted and saved to Database!")

def show_data():
    cursor.execute("SELECT * FROM entities")
    rows = cursor.fetchall()
    output_box.delete("1.0", tk.END)
    if not rows:
        output_box.insert(tk.END, "No data found in database.")
    for row in rows:
        output_box.insert(tk.END, f"ID: {row[0]} | {row[2]}  ➜  {row[3]}\n")

def filter_data():
    selected = combo.get()
    if not selected:
        messagebox.showwarning("Warning", "Select a type first!")
        return
    query = "SELECT * FROM entities WHERE label = %s"
    cursor.execute(query, (selected,))
    rows = cursor.fetchall()
    output_box.delete("1.0", tk.END)
    if not rows:
        output_box.insert(tk.END, f"No results for: {selected}")
    for row in rows:
        output_box.insert(tk.END, f"ID: {row[0]} | {row[2]}  ➜  {row[3]}\n")

def delete_specific_id():
    target_id = id_entry.get().strip()
    if not target_id:
        messagebox.showwarning("Warning", "Please enter an ID to delete!")
        return

    try:
        query = "DELETE FROM entities WHERE id = %s"
        cursor.execute(query, (target_id,))
        conn.commit()
        
        if cursor.rowcount > 0:
            messagebox.showinfo("Deleted", f"Record with ID {target_id} has been removed.")
            id_entry.delete(0, tk.END)
            show_data() 
        else:
            messagebox.showwarning("Not Found", f"No record found with ID {target_id}")
            
    except mysql.connector.Error as err:
        messagebox.showerror("Error", f"Database error: {err}")

def clear_all():
    confirm = messagebox.askyesno("Confirm Delete", "This will permanently delete ALL data. Proceed?")
    if confirm:
        try:
            cursor.execute("TRUNCATE TABLE entities")
            conn.commit()
            text_box.delete("1.0", tk.END)
            output_box.delete("1.0", tk.END)
            messagebox.showinfo("Cleared", "All data deleted permanently!")
        except mysql.connector.Error as err:
            messagebox.showerror("Error", f"Failed to clear database: {err}")

def load_file():
    file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
    if file_path:
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()
        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, content)

# --- GUI Setup ---
root = tk.Tk()
root.title("Entity Extraction System (MySQL)")
root.geometry("700x800") # Height increased for layout
root.configure(bg="#f4f6f7")

tk.Label(root, text="Entity Extraction System", font=("Arial", 18, "bold"), bg="#f6fafc").pack(pady=10)
tk.Label(root, text="Enter or Load Text:", font=("Arial", 12), bg="#cfe2ec").pack()

text_box = tk.Text(root, height=6, width=75)
text_box.pack(pady=5)

# Main Action Buttons
frame = tk.Frame(root, bg="#f3f6f8")
frame.pack(pady=10)
ttk.Button(frame, text="Extract", command=extract_entities).grid(row=0, column=0, padx=5)
ttk.Button(frame, text="Show All", command=show_data).grid(row=0, column=1, padx=5)
ttk.Button(frame, text="Clear All", command=clear_all).grid(row=0, column=2, padx=5)
ttk.Button(frame, text="Load File", command=load_file).grid(row=0, column=3, padx=5)

# Specific Deletion Section
delete_frame = tk.LabelFrame(root, text="Delete Specific Record", bg="#f4f6f7", padx=10, pady=10)
delete_frame.pack(pady=10)
tk.Label(delete_frame, text="Enter ID:", bg="#f4f6f7").grid(row=0, column=0)
id_entry = ttk.Entry(delete_frame, width=10)
id_entry.grid(row=0, column=1, padx=5)
ttk.Button(delete_frame, text="Delete ID", command=delete_specific_id).grid(row=0, column=2, padx=5)

# Filter Section
tk.Label(root, text="Filter by Type:", font=("Arial", 12), bg="#f4f6f7").pack()

entity_labels = [
    "PERSON", "NORP", "FAC", "ORG", "GPE", "LOC", "PRODUCT", "EVENT", 
    "WORK_OF_ART", "LAW", "LANGUAGE", "DATE", "TIME", "PERCENT", 
    "MONEY", "QUANTITY", "ORDINAL", "CARDINAL"
]
combo = ttk.Combobox(root, values=entity_labels, state="readonly")
combo.pack()
ttk.Button(root, text="Search", command=filter_data).pack(pady=5)

# Output Window
tk.Label(root, text="Output Window:", font=("Arial", 12), bg="#f4f6f7").pack()
output_box = tk.Text(root, height=12, width=75)
output_box.pack(pady=5)

root.mainloop()

# Proper closing of connection
if 'conn' in locals() and conn.is_connected():
    cursor.close()
    conn.close()