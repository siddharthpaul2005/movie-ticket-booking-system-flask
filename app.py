from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

DATABASE = 'movie_booking.db'

def get_db_connection():
    """Create a database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')

@app.route('/api/movies', methods=['GET'])
def get_movies():
    """Get all movies."""
    try:
        conn = get_db_connection()
        movies = conn.execute('SELECT * FROM movies ORDER BY created_at DESC').fetchall()
        conn.close()
        
        return jsonify([dict(movie) for movie in movies])
    except Exception as e:                          
        return jsonify({'error': str(e)}), 500

@app.route('/api/movies/<int:movie_id>', methods=['GET'])
def get_movie(movie_id):
    """Get a specific movie by ID."""
    try:
        conn = get_db_connection()
        movie = conn.execute('SELECT * FROM movies WHERE id = ?', (movie_id,)).fetchone()
        conn.close()
        
        if movie is None:
            return jsonify({'error': 'Movie not found'}), 404
        
        return jsonify(dict(movie))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/showtimes/<int:movie_id>', methods=['GET'])
def get_showtimes(movie_id):
    """Get all showtimes for a specific movie."""
    try:
        conn = get_db_connection()
        showtimes = conn.execute('''
            SELECT s.*, m.title as movie_title
            FROM showtimes s
            JOIN movies m ON s.movie_id = m.id
            WHERE s.movie_id = ?
            ORDER BY s.show_date, s.show_time
        ''', (movie_id,)).fetchall()
        conn.close()
        
        return jsonify([dict(showtime) for showtime in showtimes])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/seats/<int:showtime_id>', methods=['GET'])
def get_seats(showtime_id):
    """Get all seats for a specific showtime."""
    try:
        conn = get_db_connection()
        seats = conn.execute('''
            SELECT seat_number, is_booked
            FROM seats
            WHERE showtime_id = ?
            ORDER BY seat_number
        ''', (showtime_id,)).fetchall()
        conn.close()
        
        return jsonify([dict(seat) for seat in seats])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/bookings', methods=['POST'])
def create_booking():
    """Create a new booking."""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['showtime_id', 'customer_name', 'customer_email', 
                          'customer_phone', 'seat_numbers']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        showtime_id = data['showtime_id']
        customer_name = data['customer_name']
        customer_email = data['customer_email']
        customer_phone = data['customer_phone']
        seat_numbers = data['seat_numbers']  # List of seat numbers
        
        if not seat_numbers or len(seat_numbers) == 0:
            return jsonify({'error': 'No seats selected'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get showtime details
        showtime = cursor.execute('''
            SELECT * FROM showtimes WHERE id = ?
        ''', (showtime_id,)).fetchone()
        
        if showtime is None:
            conn.close()
            return jsonify({'error': 'Showtime not found'}), 404
        
        # Check if seats are available
        for seat_num in seat_numbers:
            seat = cursor.execute('''
                SELECT is_booked FROM seats 
                WHERE showtime_id = ? AND seat_number = ?
            ''', (showtime_id, seat_num)).fetchone()
            
            if seat is None:
                conn.close()
                return jsonify({'error': f'Seat {seat_num} does not exist'}), 400
            
            if seat['is_booked']:
                conn.close()
                return jsonify({'error': f'Seat {seat_num} is already booked'}), 400
        
        # Check if enough seats available
        if showtime['available_seats'] < len(seat_numbers):
            conn.close()
            return jsonify({'error': 'Not enough seats available'}), 400
        
        # Calculate total amount
        num_seats = len(seat_numbers)
        total_amount = num_seats * showtime['price']
        
        # Create booking
        cursor.execute('''
            INSERT INTO bookings (showtime_id, customer_name, customer_email, 
                                 customer_phone, num_seats, seat_numbers, total_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (showtime_id, customer_name, customer_email, customer_phone, 
              num_seats, ','.join(seat_numbers), total_amount))
        
        booking_id = cursor.lastrowid
        
        # Update seats as booked
        for seat_num in seat_numbers:
            cursor.execute('''
                UPDATE seats 
                SET is_booked = 1, booking_id = ?
                WHERE showtime_id = ? AND seat_number = ?
            ''', (booking_id, showtime_id, seat_num))
        
        # Update available seats in showtime
        cursor.execute('''
            UPDATE showtimes 
            SET available_seats = available_seats - ?
            WHERE id = ?
        ''', (num_seats, showtime_id))
        
        conn.commit()
        
        # Get the created booking
        booking = cursor.execute('''
            SELECT b.*, s.show_date, s.show_time, s.screen_name, m.title as movie_title
            FROM bookings b
            JOIN showtimes s ON b.showtime_id = s.id
            JOIN movies m ON s.movie_id = m.id
            WHERE b.id = ?
        ''', (booking_id,)).fetchone()
        
        conn.close()
        
        return jsonify({
            'message': 'Booking successful',
            'booking': dict(booking)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/bookings/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    """Get booking details."""
    try:
        conn = get_db_connection()
        booking = conn.execute('''
            SELECT b.*, s.show_date, s.show_time, s.screen_name, s.price,
                   m.title as movie_title, m.duration, m.genre, m.rating
            FROM bookings b
            JOIN showtimes s ON b.showtime_id = s.id
            JOIN movies m ON s.movie_id = m.id
            WHERE b.id = ?
        ''', (booking_id,)).fetchone()
        conn.close()
        
        if booking is None:
            return jsonify({'error': 'Booking not found'}), 404
        
        return jsonify(dict(booking))
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Initialize database if it doesn't exist
    if not os.path.exists(DATABASE):
        from database import init_db
        init_db()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
