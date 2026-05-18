# Entity Extraction System

A desktop application that uses NLP to extract named entities from text and stores them in a MySQL database. Built with spaCy, Tkinter, and MySQL.

---

## Features

- Extract named entities (people, organizations, locations, dates, etc.) from any text
- Load text directly from `.txt` files
- Save extracted entities to a MySQL database automatically
- View all stored records in the output panel
- Filter records by entity label type
- Delete individual records by ID or clear the entire database
- Clean, user-friendly GUI built with Tkinter

---

## Requirements

- Python 3.8+
- MySQL Server running locally
- spaCy English model (`en_core_web_md` or `en_core_web_sm`)

### Python Dependencies

```
spacy==3.8.1
mysql-connector-python==8.2.0
```

Install them with:

```bash
pip install -r requirements.txt
```

Then download a spaCy model:

```bash
python -m spacy download en_core_web_md
```

Or the smaller model:

```bash
python -m spacy download en_core_web_sm
```

---

## Database Setup

The app connects to a local MySQL instance with these default settings:

| Setting  | Value                  |
|----------|------------------------|
| Host     | localhost              |
| User     | root                   |
| Database | extraction             |

Make sure the `extraction` database exists before running the app:

```sql
CREATE DATABASE extraction;
```

The `entities` table is created automatically on first run.

> **Note:** Update the database credentials in `entity extract main.py` if your MySQL setup differs.

---

## How to Run

```bash
python "entity extract main.py"
```

---

## Usage

1. **Paste or load text** — Type directly into the input box or click **Load File** to open a `.txt` file.
2. **Extract Entities** — Click the button to run NLP extraction. Results appear in the output panel and are saved to the database.
3. **Show All Records** — Displays every saved entity from the database.
4. **Filter** — Select an entity label from the dropdown and click **Filter** to narrow results.
5. **Delete by ID** — Enter a record ID and click **Delete ID** to remove a specific entry.
6. **Clear Database** — Removes all records permanently (confirmation required).

---

## Supported Entity Labels

| Label       | Description                        |
|-------------|------------------------------------|
| PERSON      | People, including fictional        |
| ORG         | Companies, agencies, institutions  |
| GPE         | Countries, cities, states          |
| LOC         | Non-GPE locations                  |
| DATE        | Absolute or relative dates         |
| TIME        | Times smaller than a day           |
| MONEY       | Monetary values                    |
| PERCENT     | Percentage values                  |
| PRODUCT     | Objects, vehicles, foods, etc.     |
| EVENT       | Named events (hurricanes, battles) |
| LANGUAGE    | Named languages                    |
| LAW         | Named legal documents              |
| WORK_OF_ART | Titles of books, songs, etc.       |
| CARDINAL    | Numerals not under another type    |
| ORDINAL     | "first", "second", etc.            |
| QUANTITY    | Measurements (weight, distance)    |
| NORP        | Nationalities, religious groups    |
| FAC         | Buildings, airports, highways      |

---

## Project Structure

```
Entity extraction/
├── entity extract main.py   # Main application
├── file.txt                 # Sample input text
├── requirements.txt         # Python dependencies
└── README.md
```
