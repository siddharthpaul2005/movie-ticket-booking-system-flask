import sqlite3
import os

DATABASE = 'movie_booking.db'

def init_db():
    """Initialize the database with schema and sample data."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Create movies table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            duration INTEGER NOT NULL,
            genre TEXT,
            rating TEXT,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create showtimes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS showtimes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            movie_id INTEGER NOT NULL,
            show_date DATE NOT NULL,
            show_time TIME NOT NULL,
            screen_name TEXT NOT NULL,
            total_seats INTEGER NOT NULL DEFAULT 50,
            available_seats INTEGER NOT NULL DEFAULT 50,
            price DECIMAL(10, 2) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (movie_id) REFERENCES movies(id)
        )
    ''')
    
    # Create bookings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            showtime_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            customer_phone TEXT NOT NULL,
            num_seats INTEGER NOT NULL,
            seat_numbers TEXT NOT NULL,
            total_amount DECIMAL(10, 2) NOT NULL,
            booking_status TEXT DEFAULT 'confirmed',
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (showtime_id) REFERENCES showtimes(id)
        )
    ''')
    
    # Create seats table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS seats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            showtime_id INTEGER NOT NULL,
            seat_number TEXT NOT NULL,
            is_booked BOOLEAN DEFAULT 0,
            booking_id INTEGER,
            FOREIGN KEY (showtime_id) REFERENCES showtimes(id),
            FOREIGN KEY (booking_id) REFERENCES bookings(id),
            UNIQUE(showtime_id, seat_number)
        )
    ''')
    
    # Check if sample data already exists
    cursor.execute('SELECT COUNT(*) FROM movies')
    if cursor.fetchone()[0] == 0:
        # Insert sample movies
        sample_movies = [
            ('The Dark Knight', 'Batman fights the Joker in Gotham City', 152, 'Action, Crime, Drama', 'PG-13', 'https://images.unsplash.com/photo-1509347528160-9a9e33742cdb?w=400'),
            ('Inception', 'A thief who steals corporate secrets through dream-sharing technology', 148, 'Action, Sci-Fi, Thriller', 'PG-13', 'https://images.unsplash.com/photo-1485846234645-a62644f84728?w=400'),
            ('The Shawshank Redemption', 'Two imprisoned men bond over years, finding redemption', 142, 'Drama', 'R', 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=400'),
            ('Interstellar', 'A team of explorers travel through a wormhole in space', 169, 'Adventure, Drama, Sci-Fi', 'PG-13', 'https://images.unsplash.com/photo-1419242902214-272b3f66ee7a?w=400'),
            ('Avengers: Endgame', 'The Avengers assemble once more to reverse Thanos\' actions', 181, 'Action, Adventure, Sci-Fi', 'PG-13', 'https://encrypted-tbn1.gstatic.com/images?q=tbn:ANd9GcRXef9DJnZiq5az0UnjkmvkQufOQ5MFnF7HATYRUXN913swRuH1')
        ]
        
        cursor.executemany('''
            INSERT INTO movies (title, description, duration, genre, rating, image_url)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_movies)
        
        # Insert sample showtimes
        sample_showtimes = [
            (1, '2025-11-08', '10:00', 'Screen 1', 50, 50, 12.99),
            (1, '2025-11-08', '14:00', 'Screen 1', 50, 50, 12.99),
            (1, '2025-11-08', '18:00', 'Screen 2', 50, 50, 15.99),
            (2, '2025-11-08', '11:00', 'Screen 3', 50, 50, 12.99),
            (2, '2025-11-08', '16:00', 'Screen 3', 50, 50, 15.99),
            (2, '2025-11-08', '20:00', 'Screen 1', 50, 50, 15.99),
            (3, '2025-11-08', '12:00', 'Screen 2', 50, 50, 10.99),
            (3, '2025-11-08', '17:00', 'Screen 2', 50, 50, 12.99),
            (4, '2025-11-08', '13:00', 'Screen 4', 50, 50, 12.99),
            (4, '2025-11-08', '19:00', 'Screen 4', 50, 50, 15.99),
            (5, '2025-11-08', '15:00', 'Screen 5', 50, 50, 14.99),
            (5, '2025-11-08', '21:00', 'Screen 5', 50, 50, 16.99)
        ]
        
        cursor.executemany('''
            INSERT INTO showtimes (movie_id, show_date, show_time, screen_name, total_seats, available_seats, price)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sample_showtimes)
        
        # Initialize seats for each showtime (50 seats: A1-A10, B1-B10, C1-C10, D1-D10, E1-E10)
        cursor.execute('SELECT id FROM showtimes')
        showtime_ids = cursor.fetchall()
        
        seat_rows = ['A', 'B', 'C', 'D', 'E']
        seat_numbers = []
        
        for showtime_id in showtime_ids:
            for row in seat_rows:
                for num in range(1, 11):
                    seat_numbers.append((showtime_id[0], f'{row}{num}', 0, None))
        
        cursor.executemany('''
            INSERT INTO seats (showtime_id, seat_number, is_booked, booking_id)
            VALUES (?, ?, ?, ?)
        ''', seat_numbers)
    
    conn.commit()
    conn.close()
    print(f"Database initialized successfully: {DATABASE}")

if __name__ == '__main__':
    init_db()
