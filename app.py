import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Required for session management and flash messages

# Database Initialization
def init_db():
    """Initializes the SQLite database with a users table."""
    conn = sqlite3.connect('users.db')
    c = conn.cursor()
    # Create table if it doesn't exist
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  name TEXT NOT NULL, 
                  email TEXT UNIQUE NOT NULL, 
                  role TEXT NOT NULL)''')
    conn.commit()
    conn.close()

# Initialize DB on start
init_db()

@app.route('/')
def home():
    return redirect(url_for('register'))

# --- ROUTE: REGISTRATION ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handles user registration with input validation."""
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        role = request.form['role']

        # VALIDATION: Check if fields are empty
        if not name or not email or not role:
            flash("All fields are required!", "error")
            return redirect(url_for('register'))

        # VALIDATION: Basic email format check
        if '@' not in email or '.' not in email:
            flash("Invalid email format!", "error")
            return redirect(url_for('register'))

        try:
            conn = sqlite3.connect('users.db')
            c = conn.cursor()
            c.execute("INSERT INTO users (name, email, role) VALUES (?, ?, ?)", (name, email, role))
            conn.commit()
            
            # Store user email in session to simulate 'login'
            session['user_email'] = email
            flash("Registration Successful!", "success")
            return redirect(url_for('profile'))
        except sqlite3.IntegrityError:
            flash("Email already exists!", "error")
        finally:
            conn.close()

    return render_template('register.html')

# --- ROUTE: VIEW PROFILE ---
@app.route('/profile')
def profile():
    """Displays user data dynamically based on session."""
    if 'user_email' not in session:
        return redirect(url_for('register'))

    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row # Allows accessing columns by name
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email = ?", (session['user_email'],))
    user = c.fetchone()
    conn.close()

    return render_template('profile.html', user=user)

# --- ROUTE: UPDATE PROFILE ---
@app.route('/update', methods=['GET', 'POST'])
def update():
    """Preloads user data and updates it."""
    if 'user_email' not in session:
        return redirect(url_for('register'))

    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    if request.method == 'POST':
        new_name = request.form['name']
        new_role = request.form['role']
        
        # Update the record
        c.execute("UPDATE users SET name = ?, role = ? WHERE email = ?", 
                  (new_name, new_role, session['user_email']))
        conn.commit()
        conn.close()
        flash("Profile Updated Successfully!", "success")
        return redirect(url_for('profile'))

    # GET request: Preload existing data
    c.execute("SELECT * FROM users WHERE email = ?", (session['user_email'],))
    user = c.fetchone()
    conn.close()
    
    return render_template('update.html', user=user)

if __name__ == '__main__':
    app.run(debug=True)