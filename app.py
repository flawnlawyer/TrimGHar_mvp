from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
# Use environment variable for secret key in production (Render sets this)
app.secret_key = os.environ.get('SECRET_KEY', 'trimghar-dev-secret-2024')

# On Render the working directory is the repo root, so this resolves correctly
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS barbers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            services TEXT NOT NULL,
            price TEXT NOT NULL,
            image_url TEXT NOT NULL,
            bio TEXT DEFAULT 'Professional barber with years of experience.'
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            barber_id INTEGER NOT NULL,
            service TEXT NOT NULL,
            time_slot TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (barber_id) REFERENCES barbers(id)
        )
    ''')
    # Seed sample barbers if empty
    cur.execute("SELECT COUNT(*) FROM barbers")
    if cur.fetchone()[0] == 0:
        sample_barbers = [
            (
                'Arjun Sharma',
                'Classic Cut, Fade, Beard Trim, Hot Towel Shave',
                'Rs. 300',
                'https://images.unsplash.com/photo-1503951914875-452162b0f3f1?w=400&h=400&fit=crop&crop=face',
                'Arjun has 10 years of experience crafting precision cuts. Specializes in fades and classic styles.'
            ),
            (
                'Bikash Rai',
                'Modern Fade, Skin Fade, Hair Design, Color',
                'Rs. 400',
                'https://images.unsplash.com/photo-1622286342621-4bd786c2447c?w=400&h=400&fit=crop',
                'Bikash is known for his creative hair designs and flawless fades. A true artist with clippers.'
            ),
            (
                'Deepak Thapa',
                'Scissor Cut, Beard Styling, Head Massage, Kids Cut',
                'Rs. 250',
                'https://images.unsplash.com/photo-1605497788044-5a32c7078486?w=400&h=400&fit=crop',
                'Deepak brings a gentle touch to every cut. Perfect for families and those who love a relaxing experience.'
            ),
            (
                'Rohan Karki',
                'Luxury Grooming, Keratin Treatment, Perm, Highlights',
                'Rs. 600',
                'https://images.unsplash.com/photo-1621605815971-fbc98d665033?w=400&h=400&fit=crop',
                'Rohan specializes in premium grooming treatments. He trained in Bangalore and brings big-city expertise.'
            ),
        ]
        cur.executemany(
            "INSERT INTO barbers (name, services, price, image_url, bio) VALUES (?, ?, ?, ?, ?)",
            sample_barbers
        )
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
# CUSTOMER ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def index():
    conn = get_db()
    barbers = conn.execute("SELECT * FROM barbers LIMIT 4").fetchall()
    conn.close()
    return render_template('index.html', barbers=barbers)


@app.route('/barbers')
def barbers():
    conn = get_db()
    all_barbers = conn.execute("SELECT * FROM barbers").fetchall()
    conn.close()
    return render_template('barbers.html', barbers=all_barbers)


@app.route('/barber/<int:barber_id>')
def barber_detail(barber_id):
    conn = get_db()
    barber = conn.execute("SELECT * FROM barbers WHERE id = ?", (barber_id,)).fetchone()
    conn.close()
    if not barber:
        return redirect(url_for('barbers'))
    services_list = [s.strip() for s in barber['services'].split(',')]
    return render_template('barber_detail.html', barber=barber, services_list=services_list)


@app.route('/book/<int:barber_id>')
def book(barber_id):
    conn = get_db()
    barber = conn.execute("SELECT * FROM barbers WHERE id = ?", (barber_id,)).fetchone()
    conn.close()
    if not barber:
        return redirect(url_for('barbers'))
    services_list = [s.strip() for s in barber['services'].split(',')]
    time_slots = [
        '9:00 AM', '9:30 AM', '10:00 AM', '10:30 AM',
        '11:00 AM', '11:30 AM', '12:00 PM', '12:30 PM',
        '1:00 PM',  '1:30 PM',  '2:00 PM',  '2:30 PM',
        '3:00 PM',  '3:30 PM',  '4:00 PM',  '4:30 PM',
        '5:00 PM',  '5:30 PM',  '6:00 PM',  '6:30 PM',
    ]
    return render_template('booking.html', barber=barber, services_list=services_list, time_slots=time_slots)


@app.route('/submit_booking', methods=['POST'])
def submit_booking():
    customer_name = request.form.get('customer_name', '').strip()
    phone = request.form.get('phone', '').strip()
    barber_id = request.form.get('barber_id')
    service = request.form.get('service', '').strip()
    time_slot = request.form.get('time_slot', '').strip()

    if not all([customer_name, phone, barber_id, service, time_slot]):
        flash('Please fill in all fields.', 'error')
        return redirect(url_for('book', barber_id=barber_id))

    conn = get_db()
    barber = conn.execute("SELECT * FROM barbers WHERE id = ?", (barber_id,)).fetchone()
    conn.execute(
        "INSERT INTO bookings (customer_name, phone, barber_id, service, time_slot) VALUES (?, ?, ?, ?, ?)",
        (customer_name, phone, barber_id, service, time_slot)
    )
    conn.commit()
    conn.close()

    return render_template('confirmation.html',
                           customer_name=customer_name,
                           barber=barber,
                           service=service,
                           time_slot=time_slot)


# ─────────────────────────────────────────────
# ADMIN ROUTES
# ─────────────────────────────────────────────

@app.route('/admin')
def admin():
    conn = get_db()
    bookings = conn.execute('''
        SELECT b.*, br.name as barber_name
        FROM bookings b
        JOIN barbers br ON b.barber_id = br.id
        ORDER BY b.created_at DESC
    ''').fetchall()
    barber_list = conn.execute("SELECT * FROM barbers ORDER BY name").fetchall()
    total_barbers = conn.execute("SELECT COUNT(*) FROM barbers").fetchone()[0]
    total_bookings = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
    pending = conn.execute("SELECT COUNT(*) FROM bookings WHERE status='pending'").fetchone()[0]
    conn.close()
    return render_template('admin.html', bookings=bookings,
                           barber_list=barber_list,
                           total_barbers=total_barbers,
                           total_bookings=total_bookings,
                           pending=pending)


@app.route('/admin/update_status/<int:booking_id>', methods=['POST'])
def update_status(booking_id):
    new_status = request.form.get('status')
    conn = get_db()
    conn.execute("UPDATE bookings SET status = ? WHERE id = ?", (new_status, booking_id))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))


@app.route('/admin/add', methods=['GET', 'POST'])
def add_barber():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        services = request.form.get('services', '').strip()
        price = request.form.get('price', '').strip()
        image_url = request.form.get('image_url', '').strip()
        bio = request.form.get('bio', '').strip()

        if not all([name, services, price, image_url]):
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('add_barber'))

        conn = get_db()
        conn.execute(
            "INSERT INTO barbers (name, services, price, image_url, bio) VALUES (?, ?, ?, ?, ?)",
            (name, services, price, image_url, bio or 'Professional barber with years of experience.')
        )
        conn.commit()
        conn.close()
        flash(f'Barber "{name}" added successfully!', 'success')
        return redirect(url_for('admin'))

    return render_template('add_barber.html')


@app.route('/admin/delete/<int:barber_id>')
def delete_barber(barber_id):
    conn = get_db()
    barber = conn.execute("SELECT name FROM barbers WHERE id = ?", (barber_id,)).fetchone()
    if barber:
        conn.execute("DELETE FROM barbers WHERE id = ?", (barber_id,))
        conn.execute("DELETE FROM bookings WHERE barber_id = ?", (barber_id,))
        conn.commit()
        flash(f'Barber "{barber["name"]}" removed.', 'success')
    conn.close()
    return redirect(url_for('admin'))


@app.route('/admin/edit/<int:barber_id>', methods=['GET', 'POST'])
def edit_barber(barber_id):
    conn = get_db()
    barber = conn.execute("SELECT * FROM barbers WHERE id = ?", (barber_id,)).fetchone()
    if not barber:
        flash('Barber not found.', 'error')
        conn.close()
        return redirect(url_for('admin'))

    if request.method == 'POST':
        name      = request.form.get('name', '').strip()
        services  = request.form.get('services', '').strip()
        price     = request.form.get('price', '').strip()
        image_url = request.form.get('image_url', '').strip()
        bio       = request.form.get('bio', '').strip()

        if not all([name, services, price, image_url]):
            flash('Please fill in all required fields.', 'error')
            conn.close()
            return redirect(url_for('edit_barber', barber_id=barber_id))

        conn.execute(
            "UPDATE barbers SET name=?, services=?, price=?, image_url=?, bio=? WHERE id=?",
            (name, services, price, image_url,
             bio or 'Professional barber with years of experience.', barber_id)
        )
        conn.commit()
        conn.close()
        flash(f'Barber "{name}" updated successfully!', 'success')
        return redirect(url_for('admin'))

    conn.close()
    return render_template('edit_barber.html', barber=barber)


@app.route('/admin/delete_booking/<int:booking_id>')
def delete_booking(booking_id):
    conn = get_db()
    conn.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()
    flash('Booking removed.', 'success')
    return redirect(url_for('admin'))


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    return render_template('404.html', error_code=500,
                           error_msg="Something went wrong on our end."), 500


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
else:
    # Called by gunicorn on Render
    init_db()
