from flask import Flask, render_template, request, redirect, url_for, flash, session
import database
from models import Member, Trainer, Package, Payment
import pandas as pd
import matplotlib.pyplot as plt
plt.switch_backend('Agg')
import io
import base64
import os
from datetime import date
from dateutil.relativedelta import relativedelta
from functools import wraps

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# Uygulama başladığında veritabanını ilklendir
database.init_db()

# --- AUTHENTICATION ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            flash('Lütfen önce giriş yapın.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'admin' and password == 'admin123':
            session['logged_in'] = True
            flash('Başarıyla giriş yaptınız.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Hatalı kullanıcı adı veya şifre.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('Çıkış yapıldı.', 'info')
    return redirect(url_for('index'))

@app.route('/')
def index():
    """Yeni Landing Page"""
    return render_template('landing.html')

@app.route('/hemen-basla')
def packages_public():
    """Herkese açık paket listesi"""
    packages = database.query_db("SELECT * FROM packages")
    return render_template('public_packages.html', packages=packages)

@app.route('/dashboard')
@login_required
def dashboard():
    """
    Ana sayfa: Özet istatistikler ve Dashboard.
    """
    # Verileri çek
    # Aktif üyeler: end_date null olanlar veya bugünden büyük/eşit olanlar
    query_members = "SELECT COUNT(*) as count FROM members WHERE end_date IS NULL OR end_date >= DATE('now')"
    active_members = database.query_db(query_members, one=True)['count']
    
    query_trainers = "SELECT COUNT(*) as count FROM trainers"
    active_trainers = database.query_db(query_trainers, one=True)['count']
    
    # İstatistikler (bu istatistikler artık ana sayfada farklı bir yerde kullanılabilir veya kaldırılabilir ama şimdilik tutalım)
    stats = {
        'total_members': active_members,
        'total_trainers': active_trainers,
    }
    
    return render_template('index.html', stats=stats)

# --- MEMBERS ROUTES ---
@app.route('/members')
@login_required
def list_members():
    query = """
    SELECT m.*, t.name as trainer_name, p.name as package_name 
    FROM members m
    LEFT JOIN trainers t ON m.trainer_id = t.id
    LEFT JOIN packages p ON m.package_id = p.id
    """
    members = database.query_db(query)
    return render_template('members.html', members=members)

@app.route('/members/add', methods=['GET', 'POST'])
@login_required
def add_member():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        gender = request.form['gender']
        birth_date = request.form['birth_date']
        trainer_id = request.form['trainer_id'] or None
        package_id = request.form['package_id'] or None
        
        # Bitiş tarihini hesapla
        end_date = None
        if package_id:
            package = database.query_db("SELECT duration_months FROM packages WHERE id = ?", (package_id,), one=True)
            if package:
                duration = package['duration_months']
                end_date = date.today() + relativedelta(months=duration)
        
        try:
            conn = database.get_db_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO members (name, email, phone, gender, birth_date, trainer_id, package_id, end_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (name, email, phone, gender, birth_date, trainer_id, package_id, end_date)
            )
            member_id = cur.lastrowid
            cur.execute("INSERT INTO member_stats (member_id) VALUES (?)", (member_id,))
            conn.commit()
            conn.close()
            success = True
        except Exception as e:
            print(f"Hata: veri tabanı bağlantısı kurulamadı " )
            success = False
            
        if success:
            flash('Üye başarıyla eklendi.', 'success')
        else:
            flash('Üye eklenirken bir hata oluştu.', 'danger')
        return redirect(url_for('list_members'))
    
    trainers = database.query_db("SELECT id, name FROM trainers")
    packages = database.query_db("SELECT id, name FROM packages")
    return render_template('add_member.html', trainers=trainers, packages=packages)

@app.route('/members/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_member(id):
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        gender = request.form['gender']
        birth_date = request.form['birth_date']
        trainer_id = request.form['trainer_id'] or None
        package_id = request.form['package_id'] or None
        
        # Bitiş tarihini tekrar hesapla (Eğer paket değiştiyse veya her ihtimale karşı)
        end_date = None
        if package_id:
            package = database.query_db("SELECT duration_months FROM packages WHERE id = ?", (package_id,), one=True)
            if package:
                duration = package['duration_months']
                # Eğer kullanıcının mevcut bir join_date'i varsa ona göre mi, yoksa bugüne göre mi?
                # Üyeliği yeniliyormuş gibi bugünden itibaren süreyi uzatalım
                end_date = date.today() + relativedelta(months=duration)
        
        success = database.execute_db(
            "UPDATE members SET name=?, email=?, phone=?, gender=?, birth_date=?, trainer_id=?, package_id=?, end_date=? WHERE id=?",
            (name, email, phone, gender, birth_date, trainer_id, package_id, end_date, id)
        )
        if success:
            flash('Üye bilgileri güncellendi.', 'success')
        return redirect(url_for('list_members'))
    
    member = database.query_db("SELECT * FROM members WHERE id = ?", (id,), one=True)
    trainers = database.query_db("SELECT id, name FROM trainers")
    packages = database.query_db("SELECT id, name FROM packages")
    return render_template('edit_member.html', member=member, trainers=trainers, packages=packages)

@app.route('/members/delete/<int:id>')
@login_required
def delete_member(id):
    success = database.execute_db("DELETE FROM members WHERE id = ?", (id,))
    if success:
        flash('Üye silindi.', 'success')
    return redirect(url_for('list_members'))

# --- TRAINERS ROUTES ---
@app.route('/trainers')
@login_required
def list_trainers():
    trainers = database.query_db("SELECT * FROM trainers")
    return render_template('trainers.html', trainers=trainers)

@app.route('/trainers/add', methods=['GET', 'POST'])
@login_required
def add_trainer():
    if request.method == 'POST':
        name = request.form['name']
        specialty = request.form['specialty']
        phone = request.form['phone']
        email = request.form['email']
        
        success = database.execute_db(
            "INSERT INTO trainers (name, specialty, phone, email) VALUES (?, ?, ?, ?)",
            (name, specialty, phone, email)
        )
        if success:
            flash('Antrenör eklendi.', 'success')
        return redirect(url_for('list_trainers'))
    return render_template('add_trainer.html')

@app.route('/trainers/delete/<int:id>')
@login_required
def delete_trainer(id):
    success = database.execute_db("DELETE FROM trainers WHERE id = ?", (id,))
    if success:
        flash('Antrenör silindi.', 'success')
    return redirect(url_for('list_trainers'))

# --- PACKAGES ROUTES ---
@app.route('/packages')
@login_required
def list_packages():
    packages = database.query_db("SELECT * FROM packages")
    return render_template('packages.html', packages=packages)

# --- PAYMENTS ROUTES ---
@app.route('/payments')
@login_required
def list_payments():
    query = """
    SELECT p.*, m.name as member_name 
    FROM payments p
    JOIN members m ON p.member_id = m.id
    """
    payments = database.query_db(query)
    return render_template('payments.html', payments=payments)

@app.route('/payments/add', methods=['GET', 'POST'])
@login_required
def add_payment():
    if request.method == 'POST':
        member_id = request.form['member_id']
        amount = request.form['amount']
        method = request.form['payment_method']
        
        success = database.execute_db(
            "INSERT INTO payments (member_id, amount, payment_method) VALUES (?, ?, ?)",
            (member_id, amount, method)
        )
        if success:
            flash('Ödeme kaydedildi.', 'success')
        return redirect(url_for('list_payments'))
    
    members = database.query_db("SELECT id, name FROM members")
    return render_template('add_payment.html', members=members)

# --- NEW FEATURES (DASHBOARD EXPANSION) ---
@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

@app.route('/notifications')
@login_required
def notifications():
    return render_template('notifications.html')

@app.route('/category/<name>')
@login_required
def category_dashboard(name):
    # Pass the category name to the template to render dynamic fake data
    return render_template('category.html', category_name=name)

@app.route('/member/<int:id>/dashboard')
@login_required
def member_dashboard(id):
    member = database.query_db("SELECT * FROM members WHERE id = ?", (id,), one=True)
    if not member:
        flash("Üye bulunamadı.", "danger")
        return redirect(url_for('list_members'))
    
    stats = database.query_db("SELECT * FROM member_stats WHERE member_id = ?", (id,), one=True)
    if not stats:
        # Create default stats if somehow missing
        database.execute_db("INSERT INTO member_stats (member_id) VALUES (?)", (id,))
        stats = database.query_db("SELECT * FROM member_stats WHERE member_id = ?", (id,), one=True)
        
    return render_template('member_dashboard.html', member=member, stats=stats)

@app.route('/member/<int:id>/update_stats', methods=['POST'])
@login_required
def update_member_stats(id):
    steps = request.form.get('steps', type=int)
    water = request.form.get('water', type=float)
    calories = request.form.get('calories', type=int)
    heart_rate = request.form.get('heart_rate', type=int)
    
    success = database.execute_db(
        "UPDATE member_stats SET steps=?, water=?, calories=?, heart_rate=? WHERE member_id=?",
        (steps, water, calories, heart_rate, id)
    )
    if success:
        flash("Üye istatistikleri güncellendi.", "success")
    else:
        flash("İstatistik güncellenirken hata oluştu.", "danger")
    return redirect(url_for('member_dashboard', id=id))

if __name__ == '__main__':
    app.run(debug=True)
