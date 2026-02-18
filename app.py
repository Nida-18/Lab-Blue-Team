import os
import psycopg2
import psycopg2.extras
from flask import Flask, request, render_template, session, redirect
from argon2 import PasswordHasher

app = Flask(__name__)
app.secret_key = "blue_team_secret_key"
ph = PasswordHasher()

def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('DB_HOST'),
        database=os.environ.get('DB_NAME'),
        user=os.environ.get('DB_USER'),
        password=os.environ.get('DB_PASS')
    )

@app.route('/control-node', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and ph.verify(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect('/runtime/session/' + str(session['user_id']))
        return "Invalid credentials", 401
    return render_template('login.html')

@app.route('/vector/lookup')
def search():
    query = request.args.get('q', '')
    conn = get_db_connection()
    cur = conn.cursor()
    # sql injection.
    sql = f"SELECT username, role FROM users WHERE username LIKE '%{query}%'"
    try:
        cur.execute(sql)
        results = cur.fetchall()
    except Exception as e:
        return f"Database Error: {e}", 500
    finally:
        cur.close()
        conn.close()
    return render_template('search.html', results=results)


@app.route('/runtime/session/<int:user_id>')
def profile(user_id):
    if 'user_id' not in session:
        return redirect('/control-node')

    # 🔒 Authorization check
    if session['user_id'] != user_id:
        return redirect('/runtime/session/' + str(session['user_id']))
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    cur.execute("SELECT id, username, role, email FROM users WHERE id = %s", (user_id,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return render_template('profile.html', user=user)

@app.route('/disconnect')
def logout():
    session.clear()
    return redirect('/control-node')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
