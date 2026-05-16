import spacy
import mysql.connector
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# --- Load NLP Model ---
def load_nlp_model():
    try:
        return spacy.load("en_core_web_md")
    except Exception:
        try:
            return spacy.load("en_core_web_sm")
        except Exception as error:
            root_temp = tk.Tk()
            root_temp.withdraw()
            messagebox.showerror(
                "SpaCy Model Error",
                "SpaCy models are not installed. Install 'en_core_web_md' or 'en_core_web_sm'."
            )
            root_temp.destroy()
            raise error

nlp = load_nlp_model()

# --- MySQL Connection ---
try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Root@1995",
        database="extraction",
        auth_plugin="mysql_native_password"
    )
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS entities (
            id INT AUTO_INCREMENT PRIMARY KEY,
            text TEXT,
            entity VARCHAR(255),
            label VARCHAR(100)
        )
        """
    )
    conn.commit()
except mysql.connector.Error as err:
    root_temp = tk.Tk()
    root_temp.withdraw()
    messagebox.showerror("Database Error", f"MySQL Error: {err}")
    root_temp.destroy()
    raise SystemExit

# --- Application Functions ---

def set_status(message: str):
    status_label.config(text=message)


def append_output(message: str):
    output_box.config(state="normal")
    output_box.insert(tk.END, message + "\n")
    output_box.see(tk.END)
    output_box.config(state="disabled")


def clear_output():
    output_box.config(state="normal")
    output_box.delete("1.0", tk.END)
    output_box.config(state="disabled")


def extract_entities():
    text = text_box.get("1.0", tk.END).strip()
    if not text:
        messagebox.showwarning("Warning", "Please enter or load some text first.")
        set_status("No text to process.")
        return

    doc = nlp(text)
    clear_output()

    if not doc.ents:
        append_output("No entities were found in the text.")
        set_status("Extraction complete: no entities found.")
        return

    saved = 0
    for ent in doc.ents:
        query = "INSERT INTO entities (text, entity, label) VALUES (%s, %s, %s)"
        values = (text, ent.text, ent.label_)
        cursor.execute(query, values)
        saved += 1
        append_output(f"{ent.text}  ?  {ent.label_}")

    conn.commit()
    messagebox.showinfo("Success", f"{saved} entities extracted and saved to the database.")
    set_status(f"Extraction complete: {saved} entities saved.")


def show_data():
    cursor.execute("SELECT id, entity, label FROM entities ORDER BY id")
    rows = cursor.fetchall()
    clear_output()
    if not rows:
        append_output("No data found in the database.")
        set_status("Database is empty.")
        return

    for row in rows:
        append_output(f"ID: {row[0]} | {row[1]}  ?  {row[2]}")

    set_status(f"Loaded {len(rows)} records from database.")


def filter_data():
    selected = combo.get()
    if not selected:
        messagebox.showwarning("Warning", "Choose a label type to filter.")
        set_status("No filter selection made.")
        return

    cursor.execute("SELECT id, entity, label FROM entities WHERE label = %s ORDER BY id", (selected,))
    rows = cursor.fetchall()
    clear_output()
    if not rows:
        append_output(f"No entities found for label: {selected}")
        set_status(f"Filter applied: 0 results for {selected}.")
        return

    for row in rows:
        append_output(f"ID: {row[0]} | {row[1]}  ?  {row[2]}")

    set_status(f"Filter applied: {len(rows)} result(s) for {selected}.")


def delete_specific_id():
    target_id = id_entry.get().strip()
    if not target_id:
        messagebox.showwarning("Warning", "Enter an ID to delete.")
        set_status("Delete canceled: no ID provided.")
        return

    if not target_id.isdigit():
        messagebox.showwarning("Warning", "ID must be a number.")
        set_status("Delete canceled: invalid ID value.")
        return

    try:
        cursor.execute("DELETE FROM entities WHERE id = %s", (int(target_id),))
        conn.commit()
        if cursor.rowcount:
            messagebox.showinfo("Deleted", f"Record with ID {target_id} was deleted.")
            set_status(f"Record {target_id} deleted.")
            id_entry.delete(0, tk.END)
            show_data()
        else:
            messagebox.showwarning("Not Found", f"No record exists with ID {target_id}.")
            set_status(f"Delete attempted: ID {target_id} not found.")
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"{err}")
        set_status("Database operation failed.")


def clear_all():
    if not messagebox.askyesno("Confirm Clear", "Delete all records from the database permanently?"):
        set_status("Clear all canceled.")
        return

    try:
        cursor.execute("TRUNCATE TABLE entities")
        conn.commit()
        text_box.delete("1.0", tk.END)
        clear_output()
        messagebox.showinfo("Cleared", "All database records have been removed.")
        set_status("All database records cleared.")
    except mysql.connector.Error as err:
        messagebox.showerror("Error", f"Failed to clear database: {err}")
        set_status("Failed to clear database.")


def clear_text():
    text_box.delete("1.0", tk.END)
    set_status("Input text cleared.")


def load_file():
    file_path = filedialog.askopenfilename(
        filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        title="Load text file"
    )
    if not file_path:
        set_status("File load canceled.")
        return

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()
        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, content)
        set_status(f"Loaded file: {file_path}")
    except Exception as err:
        messagebox.showerror("File Error", f"Unable to read file: {err}")
        set_status("Failed to load file.")


def on_close():
    if messagebox.askokcancel("Quit", "Are you sure you want to exit?"):
        try:
            if conn.is_connected():
                cursor.close()
                conn.close()
        except Exception:
            pass
        root.destroy()


# --- GUI Setup ---
root = tk.Tk()
root.title("Entity Extraction System")
root.geometry("820x760")
root.minsize(760, 700)
root.configure(bg="#eef3f7")

style = ttk.Style(root)
style.theme_use("clam")
style.configure("TLabel", background="#eef3f7", font=("Segoe UI", 11))
style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), background="#eef3f7")
style.configure("TButton", font=("Segoe UI", 10), padding=8)
style.configure("TFrame", background="#eef3f7")
style.configure("TEntry", padding=5)
style.configure("TLabelframe", background="#eef3f7")
style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"))

header_frame = ttk.Frame(root)
header_frame.pack(fill="x", pady=(12, 8), padx=12)

header_label = ttk.Label(header_frame, text="Entity Extraction System", style="Header.TLabel")
header_label.pack(side="left", padx=(8, 0))

status_frame = ttk.Frame(root)
status_frame.pack(fill="x", padx=12, pady=(0, 12))

status_label = ttk.Label(status_frame, text="Ready.", anchor="w")
status_label.pack(fill="x", padx=4, pady=2)

input_frame = ttk.LabelFrame(root, text="Input Text")
input_frame.pack(fill="both", padx=12, pady=(0, 10), expand=True)

text_scroll = ttk.Scrollbar(input_frame, orient="vertical")
text_box = tk.Text(input_frame, wrap="word", height=10, font=("Segoe UI", 11), padx=8, pady=8)
text_box.configure(yscrollcommand=text_scroll.set, relief="flat", bg="#ffffff")
text_scroll.config(command=text_box.yview)
text_scroll.pack(side="right", fill="y")
text_box.pack(fill="both", expand=True, padx=8, pady=8)

control_frame = ttk.Frame(root)
control_frame.pack(fill="x", padx=12, pady=(0, 10))

extract_button = ttk.Button(control_frame, text="Extract Entities", command=extract_entities)
show_button = ttk.Button(control_frame, text="Show All Records", command=show_data)
clear_text_button = ttk.Button(control_frame, text="Clear Text", command=clear_text)
load_button = ttk.Button(control_frame, text="Load File", command=load_file)
clear_db_button = ttk.Button(control_frame, text="Clear Database", command=clear_all)

extract_button.grid(row=0, column=0, padx=4, pady=4, sticky="ew")
show_button.grid(row=0, column=1, padx=4, pady=4, sticky="ew")
clear_text_button.grid(row=0, column=2, padx=4, pady=4, sticky="ew")
load_button.grid(row=0, column=3, padx=4, pady=4, sticky="ew")
clear_db_button.grid(row=0, column=4, padx=4, pady=4, sticky="ew")
control_frame.columnconfigure((0, 1, 2, 3, 4), weight=1)

bottom_frame = ttk.Frame(root)
bottom_frame.pack(fill="both", padx=12, pady=(0, 12), expand=True)

left_panel = ttk.Frame(bottom_frame)
left_panel.pack(side="left", fill="both", expand=True, padx=(0, 6))

right_panel = ttk.Frame(bottom_frame)
right_panel.pack(side="right", fill="both", expand=True, padx=(6, 0))

filter_frame = ttk.LabelFrame(left_panel, text="Filter & Delete")
filter_frame.pack(fill="x", pady=(0, 10))

label_filter = ttk.Label(filter_frame, text="Entity type:")
label_filter.grid(row=0, column=0, sticky="w", padx=8, pady=6)
combo = ttk.Combobox(filter_frame, values=[
    "PERSON", "NORP", "FAC", "ORG", "GPE", "LOC", "PRODUCT", "EVENT",
    "WORK_OF_ART", "LAW", "LANGUAGE", "DATE", "TIME", "PERCENT",
    "MONEY", "QUANTITY", "ORDINAL", "CARDINAL"
], state="readonly")
combo.grid(row=0, column=1, sticky="ew", padx=8, pady=6)
combo.current(0)

filter_button = ttk.Button(filter_frame, text="Filter", command=filter_data)
filter_button.grid(row=0, column=2, sticky="ew", padx=8, pady=6)
filter_frame.columnconfigure(1, weight=1)

delete_frame = ttk.LabelFrame(left_panel, text="Delete Record")
delete_frame.pack(fill="x")

tk.Label(delete_frame, text="Record ID:").grid(row=0, column=0, sticky="w", padx=8, pady=10)
id_entry = ttk.Entry(delete_frame, width=12)
id_entry.grid(row=0, column=1, sticky="w", padx=6, pady=10)
remove_button = ttk.Button(delete_frame, text="Delete ID", command=delete_specific_id)
remove_button.grid(row=0, column=2, sticky="ew", padx=8, pady=10)
delete_frame.columnconfigure(2, weight=1)

output_frame = ttk.LabelFrame(left_panel, text="Output")
output_frame.pack(fill="both", expand=True)

output_scroll = ttk.Scrollbar(output_frame, orient="vertical")
output_box = tk.Text(output_frame, wrap="word", height=14, font=("Segoe UI", 11), padx=8, pady=8)
output_box.configure(state="disabled", yscrollcommand=output_scroll.set, relief="flat", bg="#ffffff")
output_scroll.config(command=output_box.yview)
output_scroll.pack(side="right", fill="y")
output_box.pack(fill="both", expand=True, padx=8, pady=8)

info_frame = ttk.LabelFrame(right_panel, text="Usage Tips")
info_frame.pack(fill="both", expand=True)

tip_text = (
    "- Paste or load text on the left then click Extract Entities.\n"
    "- Use Show All Records to inspect saved entities.\n"
    "- Filter by entity label to narrow results.\n"
    "- Delete individual records by ID or clear the entire database.\n"
    "- The status bar shows the latest action and progress."
)
info_label = ttk.Label(info_frame, text=tip_text, justify="left", wraplength=260)
info_label.pack(fill="both", expand=True, padx=10, pady=12)

root.protocol("WM_DELETE_WINDOW", on_close)
set_status("Ready.")
root.mainloop()
