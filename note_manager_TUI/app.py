import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "notes.db"


def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        desc TEXT NOT NULL
    )
""")
    conn.commit()
    conn.close()

def add_note():
    title = input("Enter Title: ")
    desc = input("Enter Description: ")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO notes (title,desc) values (?,?)",(title,desc))
    conn.commit()
    conn.close()
    print("Note added succesfully!")

def view_note():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("No notes found.")
    else:
        print("\nYour notes: ")
        for row in rows:
            print(f"[{row[0]}]\tTitle : {row[1]} \n\tDesc: {row[2]}")
        print()

def edit_note():
    view_note()
    note_id = input("Enter note ID to edit: ")

    new_title = input("Enter new Title : ")
    new_desc = input("Enter new desc: ")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE notes SET title = ? , content = ? WHERE id = ?",
                   (new_title,new_desc,note_id))

    conn.commit()
    conn.close()
    print("Note updated succesfully!")

def delete_note():
    view_note()
    note_id = input("Enter note ID to delete: ")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notes WHERE id= ?",(note_id,))
    conn.commit()
    conn.close()
    print("Note deleted succesfully!")

def main():
    init_db()

    while True:
        print("\n")
        print("1.Add Note")
        print("2.View Node")
        print("3.Edit Note")
        print("4.Delete Note")
        print("5.Exit")
        choice = input("Choose 1-5: ")

        match choice:
            case "1":
                add_note()
            case "2":
                view_note()
            case "3":
                edit_note()
            case "4":
                delete_note()
            case "5":
                print("BYEEEEE!")
                break
            case _:
                print("Invalid input , try again!\n")

if __name__ == "__main__":
    main()