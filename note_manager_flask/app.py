from flask import Flask, render_template,request , redirect, url_for
import sqlite3
from pathlib import Path

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DB_PATH= BASE_DIR / "notes.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

# init db
def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS notes (
                  id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT NOT NULL,
                   desc TEXT NOT NULL )
                """)
    conn.commit()
    conn.close()

# set up routes :

@app.route("/") #home route
def home(): #fetches every entry in db and return it to a html template which then lists the notes
    conn = get_connection() 
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notes")
    notes = cursor.fetchall()
    conn.close()
    return render_template("index.html",notes=notes)

@app.route("/add" ,methods=["POST"])
def add():
    title = request.form["title"]
    desc = request.form["description"]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO notes (title,desc) values (?,?)",(title,desc))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/delete/<int:note_id>", methods=["POST"])
def delete(note_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notes WHERE id= ?",(note_id,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/edit/<int:note_id>",methods=["POST"])
def edit(note_id):
    new_title = request.form["title"]
    new_desc = request.form["desc"]
    conn = get_connection()
    cursor= conn.cursor()
    cursor.execute("UPDATE notes SET title=?, desc=? WHERE id=?",(new_title,new_desc,note_id))
    conn.commit()
    conn.close()
    return redirect("/")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)