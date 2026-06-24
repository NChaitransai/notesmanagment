from flask import Flask, render_template, request, redirect, session, flash, url_for

from werkzeug.security import generate_password_hash, check_password_hash
from flask_mysqldb import MySQL

app = Flask(__name__)
mysql = MySQL(app)

app.secret_key = "notes_secret_key"

# MySQL Config
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'notesdb'



# Home
@app.route('/')
def home():
    return redirect('/login')

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO users(username,email,password) VALUES(%s,%s,%s)",
            (username,email,password)
        )

        mysql.connection.commit()
        cur.close()

        flash("Registration Successful")
        return redirect('/login')

    return render_template('register.html')

# Login
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s",(email,))
        user = cur.fetchone()
        cur.close()

        if user and check_password_hash(user[3], password):

            session['user_id'] = user[0]
            session['username'] = user[1]

            flash("Login Successful")
            return redirect('/dashboard')

        flash("Invalid Credentials")

    return render_template('login.html')

# Forgot Password
@app.route('/forgot_password', methods=['GET','POST'])
def forgot_password():

    if request.method == 'POST':

        email = request.form['email']
        new_password = generate_password_hash(
            request.form['new_password']
        )

        cur = mysql.connection.cursor()

        cur.execute(
            "UPDATE users SET password=%s WHERE email=%s",
            (new_password,email)
        )

        mysql.connection.commit()
        cur.close()

        flash("Password Updated")
        return redirect('/login')

    return render_template('forgot_password.html')

# Dashboard
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM notes WHERE user_id=%s",
        (session['user_id'],)
    )

    notes = cur.fetchall()
    cur.close()

    return render_template(
        'dashboard.html',
        notes=notes
    )

# Add Note
@app.route('/addnote', methods=['GET','POST'])
def addnote():

    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':

        title = request.form['title']
        content = request.form['content']

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO notes(title,content,user_id) VALUES(%s,%s,%s)",
            (title,content,session['user_id'])
        )

        mysql.connection.commit()
        cur.close()

        flash("Note Added")
        return redirect('/dashboard')

    return render_template('add_note.html')

# Edit Note
@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit(id):

    if 'user_id' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    if request.method == 'POST':

        title = request.form['title']
        content = request.form['content']

        cur.execute(
            """
            UPDATE notes
            SET title=%s,content=%s
            WHERE id=%s AND user_id=%s
            """,
            (title,content,id,session['user_id'])
        )

        mysql.connection.commit()

        flash("Note Updated")
        return redirect('/dashboard')

    cur.execute(
        "SELECT * FROM notes WHERE id=%s",
        (id,)
    )

    note = cur.fetchone()
    cur.close()

    return render_template(
        'edit_note.html',
        note=note
    )

# Delete Note
@app.route('/delete/<int:id>')
def delete(id):

    if 'user_id' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute(
        """
        DELETE FROM notes
        WHERE id=%s AND user_id=%s
        """,
        (id,session['user_id'])
    )

    mysql.connection.commit()
    cur.close()

    flash("Note Deleted")

    return redirect('/dashboard')

# Logout
@app.route('/logout')
def logout():

    session.clear()

    flash("Logged Out")

    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)