from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this to a random secret key

# Database setup
DATABASE = 'notes.db'

def init_db():
    """Initialize the database with notes table"""
    with sqlite3.connect(DATABASE) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Display all notes"""
    conn = get_db_connection()
    notes = conn.execute('SELECT * FROM notes ORDER BY updated_at DESC').fetchall()
    conn.close()
    return render_template('index.html', notes=notes)

@app.route('/create', methods=['GET', 'POST'])
def create_note():
    """Create a new note"""
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        
        if not title:
            flash('Title is required!')
            return render_template('create.html')
        
        conn = get_db_connection()
        conn.execute('INSERT INTO notes (title, content) VALUES (?, ?)',
                    (title, content))
        conn.commit()
        conn.close()
        
        flash('Note created successfully!')
        return redirect(url_for('index'))
    
    return render_template('create.html')

@app.route('/note/<int:id>')
def view_note(id):
    """View a single note"""
    conn = get_db_connection()
    note = conn.execute('SELECT * FROM notes WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if note is None:
        flash('Note not found!')
        return redirect(url_for('index'))
    
    return render_template('view.html', note=note)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_note(id):
    """Edit an existing note"""
    conn = get_db_connection()
    note = conn.execute('SELECT * FROM notes WHERE id = ?', (id,)).fetchone()
    
    if note is None:
        conn.close()
        flash('Note not found!')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        
        if not title:
            flash('Title is required!')
            return render_template('edit.html', note=note)
        
        conn.execute('UPDATE notes SET title = ?, content = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
                    (title, content, id))
        conn.commit()
        conn.close()
        
        flash('Note updated successfully!')
        return redirect(url_for('view_note', id=id))
    
    conn.close()
    return render_template('edit.html', note=note)

@app.route('/delete/<int:id>', methods=['POST'])
def delete_note(id):
    """Delete a note"""
    conn = get_db_connection()
    conn.execute('DELETE FROM notes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Note deleted successfully!')
    return redirect(url_for('index'))

# Create templates directory and files
def create_templates():
    """Create HTML templates"""
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # Base template
    base_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Notes App{% endblock %}</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            margin-bottom: 30px;
        }
        .btn {
            display: inline-block;
            padding: 10px 20px;
            background-color: #007bff;
            color: white;
            text-decoration: none;
            border-radius: 4px;
            border: none;
            cursor: pointer;
        }
        .btn:hover {
            background-color: #0056b3;
        }
        .btn-danger {
            background-color: #dc3545;
        }
        .btn-danger:hover {
            background-color: #c82333;
        }
        .note-card {
            border: 1px solid #ddd;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 4px;
            background-color: #fafafa;
        }
        .note-title {
            font-size: 1.2em;
            font-weight: bold;
            margin-bottom: 10px;
        }
        .note-meta {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 10px;
        }
        .form-group {
            margin-bottom: 15px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
        }
        input[type="text"], textarea {
            width: 100%;
            padding: 8px;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-sizing: border-box;
        }
        textarea {
            height: 150px;
            resize: vertical;
        }
        .flash-messages {
            margin-bottom: 20px;
        }
        .flash-message {
            padding: 10px;
            border-radius: 4px;
            margin-bottom: 10px;
        }
        .flash-success {
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .flash-error {
            background-color: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .actions {
            margin-top: 15px;
        }
        .actions a, .actions button {
            margin-right: 10px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1><a href="{{ url_for('index') }}" style="text-decoration: none; color: inherit;">My Notes</a></h1>
        </div>
        
        {% with messages = get_flashed_messages() %}
            {% if messages %}
                <div class="flash-messages">
                    {% for message in messages %}
                        <div class="flash-message flash-success">{{ message }}</div>
                    {% endfor %}
                </div>
            {% endif %}
        {% endwith %}
        
        {% block content %}{% endblock %}
    </div>
</body>
</html>'''
    
    with open('templates/base.html', 'w') as f:
        f.write(base_template)
    
    # Index template
    index_template = '''{% extends "base.html" %}

{% block content %}
<div class="actions">
    <a href="{{ url_for('create_note') }}" class="btn">Add New Note</a>
</div>

{% if notes %}
    {% for note in notes %}
        <div class="note-card">
            <div class="note-title">{{ note.title }}</div>
            <div class="note-meta">
                Created: {{ note.created_at }}
                {% if note.updated_at != note.created_at %}
                    | Updated: {{ note.updated_at }}
                {% endif %}
            </div>
            <div class="note-content">
                {{ note.content[:100] }}{% if note.content|length > 100 %}...{% endif %}
            </div>
            <div class="actions">
                <a href="{{ url_for('view_note', id=note.id) }}" class="btn">View</a>
                <a href="{{ url_for('edit_note', id=note.id) }}" class="btn">Edit</a>
                <form style="display: inline;" method="POST" action="{{ url_for('delete_note', id=note.id) }}" 
                      onsubmit="return confirm('Are you sure you want to delete this note?')">
                    <button type="submit" class="btn btn-danger">Delete</button>
                </form>
            </div>
        </div>
    {% endfor %}
{% else %}
    <div class="note-card">
        <p>No notes yet. <a href="{{ url_for('create_note') }}">Create your first note!</a></p>
    </div>
{% endif %}
{% endblock %}'''
    
    with open('templates/index.html', 'w') as f:
        f.write(index_template)
    
    # Create template
    create_template = '''{% extends "base.html" %}

{% block title %}Create Note - Notes App{% endblock %}

{% block content %}
<h2>Create New Note</h2>

<form method="POST">
    <div class="form-group">
        <label for="title">Title:</label>
        <input type="text" id="title" name="title" required>
    </div>
    
    <div class="form-group">
        <label for="content">Content:</label>
        <textarea id="content" name="content" placeholder="Write your note here..."></textarea>
    </div>
    
    <div class="actions">
        <button type="submit" class="btn">Save Note</button>
        <a href="{{ url_for('index') }}" class="btn" style="background-color: #6c757d;">Cancel</a>
    </div>
</form>
{% endblock %}'''
    
    with open('templates/create.html', 'w') as f:
        f.write(create_template)
    
    # View template
    view_template = '''{% extends "base.html" %}

{% block title %}{{ note.title }} - Notes App{% endblock %}

{% block content %}
<div class="note-card">
    <div class="note-title">{{ note.title }}</div>
    <div class="note-meta">
        Created: {{ note.created_at }}
        {% if note.updated_at != note.created_at %}
            | Updated: {{ note.updated_at }}
        {% endif %}
    </div>
    <div class="note-content" style="white-space: pre-wrap; margin-top: 15px;">{{ note.content }}</div>
</div>

<div class="actions">
    <a href="{{ url_for('edit_note', id=note.id) }}" class="btn">Edit</a>
    <form style="display: inline;" method="POST" action="{{ url_for('delete_note', id=note.id) }}" 
          onsubmit="return confirm('Are you sure you want to delete this note?')">
        <button type="submit" class="btn btn-danger">Delete</button>
    </form>
    <a href="{{ url_for('index') }}" class="btn" style="background-color: #6c757d;">Back to Notes</a>
</div>
{% endblock %}'''
    
    with open('templates/view.html', 'w') as f:
        f.write(view_template)
    
    # Edit template
    edit_template = '''{% extends "base.html" %}

{% block title %}Edit Note - Notes App{% endblock %}

{% block content %}
<h2>Edit Note</h2>

<form method="POST">
    <div class="form-group">
        <label for="title">Title:</label>
        <input type="text" id="title" name="title" value="{{ note.title }}" required>
    </div>
    
    <div class="form-group">
        <label for="content">Content:</label>
        <textarea id="content" name="content">{{ note.content }}</textarea>
    </div>
    
    <div class="actions">
        <button type="submit" class="btn">Update Note</button>
        <a href="{{ url_for('view_note', id=note.id) }}" class="btn" style="background-color: #6c757d;">Cancel</a>
    </div>
</form>
{% endblock %}'''
    
    with open('templates/edit.html', 'w') as f:
        f.write(edit_template)

if __name__ == '__main__':
    # Initialize database and create templates
    init_db()
    create_templates()
    
    print("Starting Flask Notes App...")
    print("Templates created in 'templates/' directory")
    print("Database will be created as 'notes.db'")
    print("Visit http://127.0.0.1:5000 to use the app")
    
    app.run(debug=True)