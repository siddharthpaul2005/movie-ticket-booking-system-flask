# Movie Ticket Booking System

A full-stack movie ticket booking system built with HTML, CSS, JavaScript for the frontend and Flask (Python) for the backend with SQLite database.

## Features

- 🎬 Browse available movies with details
- 📅 View showtimes for each movie
- 💺 Interactive seat selection (50 seats per showtime)
- 📝 Book tickets with customer details
- ✅ Booking confirmation with booking ID
- 🔍 Lookup existing bookings by booking ID
- 📱 Responsive design for mobile and desktop

## Technology Stack

### Frontend
- **HTML5** - Structure
- **CSS3** - Styling with modern dark theme
- **JavaScript (ES6+)** - Interactive functionality

### Backend
- **Flask** - Python web framework
- **Flask-CORS** - Cross-Origin Resource Sharing support

### Database
- **SQLite** - SQL database with 4 tables:
  - `movies` - Movie information
  - `showtimes` - Show schedules
  - `bookings` - Customer bookings
  - `seats` - Seat availability tracking

## Project Structure

```
movie-booking-system/
├── app.py                  # Flask backend application
├── database.py             # Database initialization script
├── requirements.txt        # Python dependencies
├── movie_booking.db        # SQLite database (created on first run)
├── templates/
│   └── index.html         # Main HTML template
└── static/
    ├── css/
    │   └── style.css      # Styles
    └── js/
        └── app.js         # Frontend JavaScript
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Navigate to Project Directory
```bash
cd C:\Users\User\movie-booking-system
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Initialize Database
```bash
python database.py
```

This will create the SQLite database with sample data including:
- 5 movies
- 12 showtimes
- 600 seats (50 seats × 12 showtimes)

### Step 4: Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## Usage

1. **Browse Movies**: View all available movies on the home page
2. **Select Movie**: Click on any movie to see details and showtimes
3. **Choose Showtime**: Select a date, time, and screen
4. **Select Seats**: Choose your desired seats from the interactive seat map
5. **Enter Details**: Fill in your name, email, and phone number
6. **Confirm Booking**: Review and confirm your booking
7. **Get Booking ID**: Save your booking ID to lookup your booking later

## API Endpoints

- `GET /api/movies` - Get all movies
- `GET /api/movies/<id>` - Get specific movie details
- `GET /api/showtimes/<movie_id>` - Get showtimes for a movie
- `GET /api/seats/<showtime_id>` - Get seat availability for a showtime
- `POST /api/bookings` - Create a new booking
- `GET /api/bookings/<id>` - Get booking details

## Database Schema

### Movies Table
- id (Primary Key)
- title, description, duration, genre, rating
- image_url, created_at

### Showtimes Table
- id (Primary Key)
- movie_id (Foreign Key)
- show_date, show_time, screen_name
- total_seats, available_seats, price
- created_at

### Bookings Table
- id (Primary Key)
- showtime_id (Foreign Key)
- customer_name, customer_email, customer_phone
- num_seats, seat_numbers, total_amount
- booking_status, booking_date

### Seats Table
- id (Primary Key)
- showtime_id (Foreign Key)
- seat_number (A1-E10)
- is_booked, booking_id (Foreign Key)

## Features in Detail

### Seat Layout
- 5 rows (A-E)
- 10 seats per row
- Color-coded: Available (gray), Selected (green), Booked (red)

### Booking Validation
- Maximum 10 seats per booking
- Real-time seat availability checking
- Prevents double booking

### Responsive Design
- Mobile-friendly interface
- Adapts to different screen sizes
- Touch-friendly seat selection

## Development

To modify the application:

1. **Frontend Changes**: Edit files in `templates/` and `static/`
2. **Backend Changes**: Modify `app.py`
3. **Database Changes**: Update `database.py` and re-initialize

## Sample Data

The system comes with 5 pre-loaded movies:
1. The Dark Knight
2. Inception
3. The Shawshank Redemption
4. Interstellar
5. Avengers: Endgame

Each movie has multiple showtimes scheduled for November 8, 2025.

## Troubleshooting

**Database not found error:**
```bash
python database.py
```

**Port already in use:**
Change the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

**Module not found:**
```bash
pip install -r requirements.txt
```

## Future Enhancements

- User authentication and login
- Payment gateway integration
- Email confirmation
- QR code generation for tickets
- Admin panel for managing movies and showtimes
- Movie reviews and ratings
- Advanced search and filters

## License

This project is for educational purposes.

## Author

Built as a demonstration of a full-stack web application with modern web technologies.
