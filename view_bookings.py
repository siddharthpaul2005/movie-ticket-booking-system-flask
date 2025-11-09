import sqlite3
from datetime import datetime

DATABASE = 'movie_booking.db'

def view_all_bookings():
    """Display all bookings from the database."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    bookings = cursor.execute('''
        SELECT b.*, s.show_date, s.show_time, s.screen_name, m.title as movie_title
        FROM bookings b
        JOIN showtimes s ON b.showtime_id = s.id
        JOIN movies m ON s.movie_id = m.id
        ORDER BY b.booking_date DESC
    ''').fetchall()
    
    conn.close()
    
    if not bookings:
        print("No bookings found in the database.")
        return
    
    print(f"\n{'='*100}")
    print(f"TOTAL BOOKINGS: {len(bookings)}")
    print(f"{'='*100}\n")
    
    for booking in bookings:
        print(f"Booking ID: #{booking['id']}")
        print(f"Movie: {booking['movie_title']}")
        print(f"Customer: {booking['customer_name']}")
        print(f"Email: {booking['customer_email']}")
        print(f"Phone: {booking['customer_phone']}")
        print(f"Show Date: {booking['show_date']} at {booking['show_time']}")
        print(f"Screen: {booking['screen_name']}")
        print(f"Seats: {booking['seat_numbers']} ({booking['num_seats']} seats)")
        print(f"Total Amount: ${booking['total_amount']}")
        print(f"Status: {booking['booking_status']}")
        print(f"Booked On: {booking['booking_date']}")
        print(f"{'-'*100}\n")

if __name__ == '__main__':
    view_all_bookings()
