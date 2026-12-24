import os
from dotenv import load_dotenv

load_dotenv()
from flask import Flask, render_template, request, redirect, session, flash, url_for
from database import get_db_connection
from flask_bcrypt import Bcrypt
from reportlab.pdfgen import canvas
from flask import send_file
import io
import random


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("Set FLASK_SECRET_KEY before running the app.")

bcrypt = Bcrypt(app)

@app.route('/')
def home():
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Get all airports for the search dropdown
        cur.execute("SELECT * FROM airports ORDER BY name")
        airports = cur.fetchall()
        
        cur.close()
        conn.close()
        
        return render_template("search_flight.html", airports=airports)
    except Exception as e:
        print(f"Error: {e}")
        flash("Database connection error. Please try again.", "danger")
        return render_template("search_flight.html", airports=[])

@app.route('/search', methods=['POST'])
def search():
    source = request.form['source']
    destination = request.form['destination']
    
    if source == destination:
        flash("Source and destination cannot be the same!", "warning")
        return redirect(url_for('home'))
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Get flights with airport names
        query = """
        SELECT f.*, 
               src.name as source_name, src.code as source_code,
               dst.name as destination_name, dst.code as destination_code,
               a.model as airplane_model, a.total_seats
        FROM flights f
        JOIN airports src ON f.source = src.id
        JOIN airports dst ON f.destination = dst.id
        JOIN airplanes a ON f.airplane_id = a.id
        WHERE f.source = %s AND f.destination = %s
        ORDER BY f.departure_time
        """
        cur.execute(query, (source, destination))
        flights = cur.fetchall()
        
        cur.close()
        conn.close()
        
        if not flights:
            flash("No flights found for this route. Please try different airports.", "info")
            
        return render_template("flight_results.html", flights=flights)
    except Exception as e:
        print(f"Error: {e}")
        flash(f"Error searching flights: {str(e)}", "danger")
        return redirect(url_for('home'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        # Hash password
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        try:
            conn = get_db_connection()
            cur = conn.cursor(dictionary=True)
            
            # Check if email already exists
            cur.execute("SELECT id FROM users WHERE email=%s", (email,))
            if cur.fetchone():
                flash("Email already registered!", "warning")
                return render_template("register.html")
            
            # Insert new user
            query = "INSERT INTO users(name, email, password, role) VALUES(%s, %s, %s, 'user')"
            cur.execute(query, (name, email, hashed_password))
            conn.commit()
            
            cur.close()
            conn.close()
            
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            print(f"Error: {e}")
            flash(f"Registration failed: {str(e)}", "danger")
    
    return render_template("register.html")


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        try:
            conn = get_db_connection()
            cur = conn.cursor(dictionary=True)

            cur.execute("SELECT * FROM users WHERE email=%s", (email,))
            user = cur.fetchone()

            cur.close()
            conn.close()

            # Check if user exists
            if user:

                # Verify password using bcrypt
                if bcrypt.check_password_hash(user['password'], password):

                    session['user_id'] = user['id']
                    session['user_name'] = user['name']
                    session['role'] = user['role']

                    # Redirect based on user role
                    if user['role'] == 'admin':
                        flash(f"Welcome Admin, {user['name']}!", "success")
                        return redirect(url_for('admin_dashboard'))

                    else:
                        flash(f"Welcome back, {user['name']}!", "success")
                        return redirect(url_for('home'))

                else:
                    flash("Invalid email or password!", "danger")

            else:
                flash("Invalid email or password!", "danger")

        except Exception as e:
            print(f"Error: {e}")
            flash(f"Login error: {str(e)}", "danger")

    return render_template("login.html")


@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

@app.route('/book/<int:flight_id>', methods=['GET', 'POST'])
def book(flight_id):
    if 'user_id' not in session:
        flash("Please login to book a flight.", "warning")
        return redirect(url_for('login'))
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        if request.method == 'POST':
            seat = request.form.get('seat')
            
            if not seat:
                flash("Please select a seat!", "warning")
                return redirect(url_for('book', flight_id=flight_id))
            
            ticket_number = generate_ticket()
            
            # Check if seat is already booked
            cur.execute("""
                SELECT id FROM bookings 
                WHERE flight_id=%s AND seat_number=%s AND status='CONFIRMED'
            """, (flight_id, seat))
            
            if cur.fetchone():
                flash(f"Seat {seat} is already booked! Please select another seat.", "warning")
            else:
                # Insert booking
                query = """
                INSERT INTO bookings(user_id, flight_id, seat_number, booking_date, ticket_number, status)
                VALUES(%s, %s, %s, NOW(), %s, 'CONFIRMED')
                """
                cur.execute(query, (session['user_id'], flight_id, seat, ticket_number))
                conn.commit()
                flash(f"Booking successful! Your ticket number is {ticket_number}", "success")
                cur.close()
                conn.close()
                return redirect(url_for('my_bookings'))
        
        # Get booked seats
        cur.execute("SELECT seat_number FROM bookings WHERE flight_id=%s AND status='CONFIRMED'", (flight_id,))
        booked = cur.fetchall()
        booked_seats = [b['seat_number'] for b in booked]
        
        # Get flight details
        cur.execute("""
            SELECT f.*, 
                   src.name as source_name, src.code as source_code,
                   dst.name as destination_name, dst.code as destination_code,
                   a.model as airplane_model, a.total_seats
            FROM flights f
            JOIN airports src ON f.source = src.id
            JOIN airports dst ON f.destination = dst.id
            JOIN airplanes a ON f.airplane_id = a.id
            WHERE f.id=%s
        """, (flight_id,))
        flight = cur.fetchone()
        
        if not flight:
            flash("Flight not found!", "danger")
            return redirect(url_for('home'))
        
        cur.close()
        conn.close()
        
        seats = generate_seats()
        return render_template("select_seat.html", seats=seats, booked_seats=booked_seats, flight=flight)
    
    except Exception as e:
        print(f"Error in booking: {e}")
        flash(f"Booking error: {str(e)}", "danger")
        return redirect(url_for('home'))

def generate_seats():
    rows = ['A', 'B', 'C', 'D', 'E', 'F']
    seats = []
    for r in rows:
        row = []
        for i in range(1, 7):
            row.append(f"{r}{i}")
        seats.append(row)
    return seats

def generate_ticket():
    number = random.randint(100000, 999999)
    return f"TKT{number}"

@app.route('/my_bookings')
def my_bookings():
    if 'user_id' not in session:
        flash("Please login to view bookings.", "warning")
        return redirect(url_for('login'))
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT b.*, 
                   f.flight_number, f.departure_time, f.arrival_time,
                   src.name as source_name, src.code as source_code,
                   dst.name as destination_name, dst.code as destination_code
            FROM bookings b
            JOIN flights f ON b.flight_id = f.id
            JOIN airports src ON f.source = src.id
            JOIN airports dst ON f.destination = dst.id
            WHERE b.user_id=%s
            ORDER BY b.booking_date DESC
        """, (session['user_id'],))
        bookings = cur.fetchall()
        cur.close()
        conn.close()
        
        if not bookings:
            flash("You don't have any bookings yet.", "info")
            
        return render_template("my_bookings.html", bookings=bookings)
    except Exception as e:
        print(f"Error: {e}")
        flash(f"Error loading bookings: {str(e)}", "danger")
        return render_template("my_bookings.html", bookings=[])

@app.route('/cancel/<int:booking_id>')
def cancel_booking(booking_id):
    if 'user_id' not in session:
        flash("Please login to cancel booking.", "warning")
        return redirect(url_for('login'))
    
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Check if booking belongs to user
        cur.execute("SELECT id FROM bookings WHERE id=%s AND user_id=%s", (booking_id, session['user_id']))
        if not cur.fetchone():
            flash("Booking not found!", "danger")
            return redirect(url_for('my_bookings'))
        
        cur.execute("""
            UPDATE bookings 
            SET status='CANCELLED' 
            WHERE id=%s AND user_id=%s
        """, (booking_id, session['user_id']))
        conn.commit()
        cur.close()
        conn.close()
        flash("Booking cancelled successfully.", "success")
    except Exception as e:
        print(f"Error: {e}")
        flash(f"Error cancelling booking: {str(e)}", "danger")
    
    return redirect(url_for('my_bookings'))

@app.route('/download_ticket/<int:booking_id>')
def download_ticket(booking_id):
    if 'user_id' not in session:
        flash("Please login to download ticket.", "warning")
        return redirect(url_for('login'))
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT u.name, u.email, 
                   f.flight_number, f.departure_time, f.arrival_time,
                   b.seat_number, b.ticket_number, b.booking_date,
                   src.name as source_name, src.code as source_code,
                   dst.name as destination_name, dst.code as destination_code
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            JOIN flights f ON b.flight_id = f.id
            JOIN airports src ON f.source = src.id
            JOIN airports dst ON f.destination = dst.id
            WHERE b.id=%s AND b.user_id=%s
        """, (booking_id, session['user_id']))
        
        data = cur.fetchone()
        cur.close()
        conn.close()
        
        if not data:
            flash("Booking not found!", "danger")
            return redirect(url_for('my_bookings'))
        
        # Create PDF
        buffer = io.BytesIO()
        p = canvas.Canvas(buffer)
        
        # Draw ticket
        p.setFont("Helvetica-Bold", 24)
        p.drawString(100, 800, "SkyWings Airlines")
        
        p.setFont("Helvetica-Bold", 16)
        p.drawString(100, 760, "BOARDING PASS")
        
        p.setFont("Helvetica", 12)
        p.drawString(100, 720, f"Passenger: {data['name']}")
        p.drawString(100, 700, f"Email: {data['email']}")
        p.drawString(100, 670, f"Flight: {data['flight_number']}")
        p.drawString(100, 650, f"From: {data['source_name']} ({data['source_code']})")
        p.drawString(100, 630, f"To: {data['destination_name']} ({data['destination_code']})")
        p.drawString(100, 610, f"Departure: {data['departure_time'].strftime('%d %b %Y %H:%M')}")
        p.drawString(100, 590, f"Arrival: {data['arrival_time'].strftime('%d %b %Y %H:%M')}")
        p.drawString(100, 570, f"Seat: {data['seat_number']}")
        p.drawString(100, 550, f"Ticket: {data['ticket_number']}")
        p.drawString(100, 530, f"Booking Date: {data['booking_date'].strftime('%d %b %Y %H:%M')}")
        
        # Add a border
        p.rect(50, 500, 500, 350)
        
        p.save()
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"ticket_{data['ticket_number']}.pdf",
            mimetype='application/pdf'
        )
    except Exception as e:
        print(f"Error: {e}")
        flash(f"Error generating ticket: {str(e)}", "danger")
        return redirect(url_for('my_bookings'))

# Admin routes (keep as before)
@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Unauthorized access!", "danger")
        return redirect(url_for('home'))
    return render_template("admin_dashboard.html")

@app.route('/admin/add_airport', methods=['GET', 'POST'])
def add_airport():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Unauthorized access!", "danger")
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        name = request.form['name']
        city = request.form['city']
        code = request.form['code'].upper()
        
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO airports(name, city, code) VALUES(%s, %s, %s)", (name, city, code))
            conn.commit()
            cur.close()
            conn.close()
            flash("Airport added successfully!", "success")
            return redirect(url_for('admin_dashboard'))
        except Exception as e:
            print(f"Error: {e}")
            flash(f"Error adding airport: {str(e)}", "danger")
    
    return render_template("add_airport.html")

@app.route('/admin/add_airplane', methods=['GET', 'POST'])
def add_airplane():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Unauthorized access!", "danger")
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        model = request.form['model']
        seats = request.form['seats']
        
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO airplanes(model, total_seats) VALUES(%s, %s)", (model, seats))
            conn.commit()
            cur.close()
            conn.close()
            flash("Airplane added successfully!", "success")
            return redirect(url_for('admin_dashboard'))
        except Exception as e:
            print(f"Error: {e}")
            flash(f"Error adding airplane: {str(e)}", "danger")
    
    return render_template("add_airplane.html")

@app.route('/admin/add_flight', methods=['GET', 'POST'])
def add_flight():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Unauthorized access!", "danger")
        return redirect(url_for('home'))
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        
        # Get airports for dropdown
        cur.execute("SELECT * FROM airports ORDER BY name")
        airports = cur.fetchall()
        
        # Get airplanes for dropdown
        cur.execute("SELECT * FROM airplanes ORDER BY model")
        planes = cur.fetchall()
        
        if request.method == 'POST':
            flight_number = request.form['flight_number']
            source = request.form['source']
            destination = request.form['destination']
            departure = request.form['departure']
            arrival = request.form['arrival']
            airplane = request.form['airplane']
            
            # Validate source and destination are different
            if source == destination:
                flash("Source and destination cannot be the same!", "warning")
            # Validate dates
            elif departure >= arrival:
                flash("Arrival time must be after departure time!", "warning")
            else:
                cur.execute("""
                    INSERT INTO flights(flight_number, source, destination, departure_time, arrival_time, airplane_id)
                    VALUES(%s, %s, %s, %s, %s, %s)
                """, (flight_number, source, destination, departure, arrival, airplane))
                conn.commit()
                flash("Flight added successfully!", "success")
                cur.close()
                conn.close()
                return redirect(url_for('admin_dashboard'))
        
        cur.close()
        conn.close()
        
        return render_template("add_flight.html", airports=airports, planes=planes)
    except Exception as e:
        print(f"Error: {e}")
        flash(f"Error: {str(e)}", "danger")
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/bookings')
def view_bookings():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Unauthorized access!", "danger")
        return redirect(url_for('home'))
    
    try:
        conn = get_db_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT b.*, 
                   u.name as user_name, u.email,
                   f.flight_number,
                   src.name as source_name, src.code as source_code,
                   dst.name as destination_name, dst.code as destination_code
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            JOIN flights f ON b.flight_id = f.id
            JOIN airports src ON f.source = src.id
            JOIN airports dst ON f.destination = dst.id
            ORDER BY b.booking_date DESC
        """)
        bookings = cur.fetchall()
        cur.close()
        conn.close()
        return render_template("admin_bookings.html", bookings=bookings)
    except Exception as e:
        print(f"Error: {e}")
        flash(f"Error loading bookings: {str(e)}", "danger")
        return render_template("admin_bookings.html", bookings=[])

if __name__ == '__main__':
    app.run(debug=True)