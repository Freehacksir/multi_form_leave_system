from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "your_secret_key"

# -----------------------------
# Database helper
# -----------------------------
def get_db():
    conn = sqlite3.connect('forms.db')
    return conn

# -----------------------------
# Create tables if not exists
# -----------------------------
def init_db():
    db = get_db()
    cur = db.cursor()

    # Forms tables
    cur.execute('''CREATE TABLE IF NOT EXISTS form1 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        designation TEXT,
        no_of_leave TEXT,
        previous_leave TEXT,
        ground TEXT,
        leaving_station TEXT,
        class_arrangement TEXT,
        signature TEXT,
        status TEXT DEFAULT 'Pending'
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS form2 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        dob TEXT,
        post TEXT,
        department TEXT,
        pay TEXT,
        entry_date TEXT,
        service_start TEXT,
        confirmation TEXT,
        address TEXT,
        allowances TEXT,
        leave_details TEXT,
        sunday_holidays TEXT,
        ground TEXT,
        last_leave TEXT,
        undertakings TEXT,
        place TEXT,
        signature TEXT,
        remarks TEXT,
        certificate TEXT,
        orders TEXT,
        status TEXT DEFAULT 'Pending'
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS form3 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        designation TEXT,
        additional_duty_date TEXT,
        previous_comp_off TEXT,
        comp_off_required TEXT,
        alternative_arrangement TEXT,
        signature TEXT,
        recommendation TEXT,
        sanction_orders TEXT,
        principal_orders TEXT,
        status TEXT DEFAULT 'Pending'
    )''')

    # Admin login
    cur.execute('''CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )''')

    # Create default admin if none
    cur.execute("SELECT * FROM admin")
    if not cur.fetchall():
        cur.execute("INSERT INTO admin (username,password) VALUES ('admin','Admin@123')")

    db.commit()
    db.close()

init_db()

# -----------------------------
# Routes
# -----------------------------
@app.route('/')
def index():
    return render_template('index.html')

# -----------------------------
# Form 1: Casual Leave
# -----------------------------
@app.route('/form1', methods=['GET', 'POST'])
def form1():
    if request.method == 'POST':
        data = (
            request.form['name'],
            request.form['designation'],
            request.form['no_of_leave'],
            request.form['previous_leave'],
            request.form['ground'],
            request.form['leaving_station'],
            request.form['class_arrangement'],
            request.form['signature']
        )
        db = get_db()
        cur = db.cursor()
        cur.execute('''INSERT INTO form1 
            (name, designation, no_of_leave, previous_leave, ground, leaving_station, class_arrangement, signature)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', data)
        db.commit()
        db.close()
        return render_template('success.html', form_name="Casual Leave Form")
    return render_template('form1.html')

# -----------------------------
# Form 2: Form No. 13
# -----------------------------
@app.route('/form2', methods=['GET', 'POST'])
def form2():
    if request.method == 'POST':
        data = tuple(request.form.values())
        db = get_db()
        cur = db.cursor()
        cur.execute('''INSERT INTO form2 (
            name,dob,post,department,pay,entry_date,service_start,confirmation,address,allowances,
            leave_details,sunday_holidays,ground,last_leave,undertakings,place,signature,remarks,
            certificate,orders
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', data)
        db.commit()
        db.close()
        return render_template('success.html', form_name="Form No. 13")
    return render_template('form2.html')

# -----------------------------
# Form 3: Compensation Off
# -----------------------------
@app.route('/form3', methods=['GET', 'POST'])
def form3():
    if request.method == 'POST':
        data = (
            request.form['name'],
            request.form['designation'],
            request.form['additional_duty_date'],
            request.form['previous_comp_off'],
            request.form['comp_off_required'],
            request.form['alternative_arrangement'],
            request.form['signature'],
            request.form['recommendation'],
            request.form['sanction_orders'],
            request.form['principal_orders']
        )
        db = get_db()
        cur = db.cursor()
        cur.execute('''INSERT INTO form3
            (name, designation, additional_duty_date, previous_comp_off, comp_off_required, alternative_arrangement,
             signature, recommendation, sanction_orders, principal_orders)
             VALUES (?,?,?,?,?,?,?,?,?,?)''', data)
        db.commit()
        db.close()
        return render_template('success.html', form_name="Compensation Off Form")
    return render_template('form3.html')

# -----------------------------
# Admin login
# -----------------------------
@app.route('/admin', methods=['GET','POST'])
def admin_login():
    if request.method=='POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM admin WHERE username=? AND password=?", (username,password))
        admin_user = cur.fetchone()
        db.close()
        if admin_user:
            session['admin'] = username
            return redirect('/admin_dashboard')
        else:
            return "Login Failed"
    return render_template('admin_login.html')

# -----------------------------
# Admin Dashboard
# -----------------------------
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect('/admin')
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM form1")
    form1_data = cur.fetchall()
    cur.execute("SELECT * FROM form2")
    form2_data = cur.fetchall()
    cur.execute("SELECT * FROM form3")
    form3_data = cur.fetchall()
    db.close()
    return render_template('admin_dashboard.html', form1=form1_data, form2=form2_data, form3=form3_data)

# -----------------------------
# Approve/Reject Routes
# -----------------------------
@app.route('/update_status/<form>/<int:id>/<status>')
def update_status(form, id, status):
    if 'admin' not in session:
        return redirect('/admin')
    db = get_db()
    cur = db.cursor()
    if form=='form1':
        cur.execute("UPDATE form1 SET status=? WHERE id=?", (status,id))
    elif form=='form2':
        cur.execute("UPDATE form2 SET status=? WHERE id=?", (status,id))
    elif form=='form3':
        cur.execute("UPDATE form3 SET status=? WHERE id=?", (status,id))
    db.commit()
    db.close()
    return redirect('/admin_dashboard')

# -----------------------------
# Delete Record (Optional)
# -----------------------------
@app.route('/delete/<form>/<int:id>')
def delete_record(form, id):
    if 'admin' not in session:
        return redirect('/admin')
    db = get_db()
    cur = db.cursor()
    if form=='form1':
        cur.execute("DELETE FROM form1 WHERE id=?", (id,))
    elif form=='form2':
        cur.execute("DELETE FROM form2 WHERE id=?", (id,))
    elif form=='form3':
        cur.execute("DELETE FROM form3 WHERE id=?", (id,))
    db.commit()
    db.close()
    return redirect('/admin_dashboard')

# -----------------------------
# Run App
# -----------------------------
if __name__=='__main__':
    app.run(debug=True)
