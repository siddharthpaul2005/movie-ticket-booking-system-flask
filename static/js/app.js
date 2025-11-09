// Global state
let currentMovie = null;
let selectedShowtime = null;
let selectedSeats = [];
let seatPrice = 0;

// API Base URL
const API_BASE = '/api';

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    loadMovies();
    setupNavigation();
    setupBookingForm();
});

// Navigation
function setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            const page = link.getAttribute('data-page');
            showPage(page);
            
            // Update active nav link
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
        });
    });
}

function showPage(pageName) {
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => page.classList.remove('active'));
    
    const targetPage = document.getElementById(`${pageName}-page`);
    if (targetPage) {
        targetPage.classList.add('active');
    }
    
    // Reset states when going back to movies
    if (pageName === 'movies') {
        resetBookingState();
    }
}

function resetBookingState() {
    currentMovie = null;
    selectedShowtime = null;
    selectedSeats = [];
    seatPrice = 0;
    document.getElementById('seat-selection').classList.add('hidden');
    document.getElementById('booking-form-section').classList.add('hidden');
}

// Load movies
async function loadMovies() {
    try {
        const response = await fetch(`${API_BASE}/movies`);
        const movies = await response.json();
        
        const moviesGrid = document.getElementById('movies-grid');
        
        if (movies.length === 0) {
            moviesGrid.innerHTML = '<div class="loading">No movies available</div>';
            return;
        }
        
        moviesGrid.innerHTML = movies.map(movie => `
            <div class="movie-card" onclick="selectMovie(${movie.id})">
                <img src="${movie.image_url}" alt="${movie.title}" class="movie-image">
                <div class="movie-info">
                    <div class="movie-title">${movie.title}</div>
                    <div class="movie-genre">${movie.genre}</div>
                    <div class="movie-meta">
                        <span>${movie.duration} min</span>
                        <span>${movie.rating}</span>
                    </div>
                </div>
            </div>
        `).join('');
    } catch (error) {
        showToast('Error loading movies', 'error');
        console.error('Error:', error);
    }
}

// Select movie and load details
async function selectMovie(movieId) {
    try {
        const [movieResponse, showtimesResponse] = await Promise.all([
            fetch(`${API_BASE}/movies/${movieId}`),
            fetch(`${API_BASE}/showtimes/${movieId}`)
        ]);
        
        currentMovie = await movieResponse.json();
        const showtimes = await showtimesResponse.json();
        
        // Display movie details
        document.getElementById('movie-details').innerHTML = `
            <div class="movie-details-content">
                <img src="${currentMovie.image_url}" alt="${currentMovie.title}" class="movie-poster">
                <div class="movie-details-info">
                    <h2>${currentMovie.title}</h2>
                    <p>${currentMovie.description}</p>
                    <div class="movie-tags">
                        <span class="tag">${currentMovie.genre}</span>
                        <span class="tag">${currentMovie.duration} minutes</span>
                        <span class="tag">${currentMovie.rating}</span>
                    </div>
                </div>
            </div>
        `;
        
        // Display showtimes
        const showtimesList = document.getElementById('showtimes-list');
        if (showtimes.length === 0) {
            showtimesList.innerHTML = '<p>No showtimes available</p>';
        } else {
            showtimesList.innerHTML = showtimes.map(showtime => `
                <div class="showtime-card" onclick="selectShowtime(${showtime.id}, ${showtime.price})">
                    <div class="showtime-time">${showtime.show_time}</div>
                    <div class="showtime-info">
                        <div>${formatDate(showtime.show_date)}</div>
                        <div>${showtime.screen_name}</div>
                        <div>$${showtime.price}</div>
                        <div>${showtime.available_seats} seats left</div>
                    </div>
                </div>
            `).join('');
        }
        
        showPage('booking');
    } catch (error) {
        showToast('Error loading movie details', 'error');
        console.error('Error:', error);
    }
}

// Select showtime and load seats
async function selectShowtime(showtimeId, price) {
    selectedShowtime = showtimeId;
    seatPrice = price;
    selectedSeats = [];
    
    // Update selected showtime card
    document.querySelectorAll('.showtime-card').forEach(card => {
        card.classList.remove('selected');
    });
    event.target.closest('.showtime-card').classList.add('selected');
    
    try {
        const response = await fetch(`${API_BASE}/seats/${showtimeId}`);
        const seats = await response.json();
        
        // Display seats
        displaySeats(seats);
        
        // Show seat selection section
        document.getElementById('seat-selection').classList.remove('hidden');
        document.getElementById('booking-form-section').classList.add('hidden');
        
        // Scroll to seat selection
        document.getElementById('seat-selection').scrollIntoView({ behavior: 'smooth' });
    } catch (error) {
        showToast('Error loading seats', 'error');
        console.error('Error:', error);
    }
}

// Display seats
function displaySeats(seats) {
    const seatsContainer = document.getElementById('seats-container');
    const rows = ['A', 'B', 'C', 'D', 'E'];
    
    seatsContainer.innerHTML = rows.map(row => {
        const rowSeats = seats.filter(seat => seat.seat_number.startsWith(row));
        return `
            <div class="seat-row">
                <div class="seat-label">${row}</div>
                ${rowSeats.map(seat => {
                    const status = seat.is_booked ? 'booked' : 'available';
                    return `<div class="seat ${status}" 
                                 data-seat="${seat.seat_number}"
                                 onclick="toggleSeat('${seat.seat_number}', ${seat.is_booked})">
                            </div>`;
                }).join('')}
            </div>
        `;
    }).join('');
    
    updateSummary();
}

// Toggle seat selection
function toggleSeat(seatNumber, isBooked) {
    if (isBooked) {
        showToast('This seat is already booked', 'error');
        return;
    }
    
    const seatElement = document.querySelector(`[data-seat="${seatNumber}"]`);
    
    if (selectedSeats.includes(seatNumber)) {
        // Deselect seat
        selectedSeats = selectedSeats.filter(s => s !== seatNumber);
        seatElement.classList.remove('selected');
    } else {
        // Select seat (max 10 seats)
        if (selectedSeats.length >= 10) {
            showToast('Maximum 10 seats can be selected', 'error');
            return;
        }
        selectedSeats.push(seatNumber);
        seatElement.classList.add('selected');
    }
    
    updateSummary();
}

// Update booking summary
function updateSummary() {
    const selectedSeatsText = document.getElementById('selected-seats-text');
    const totalPrice = document.getElementById('total-price');
    const proceedBtn = document.getElementById('proceed-btn');
    
    if (selectedSeats.length === 0) {
        selectedSeatsText.textContent = 'None';
        totalPrice.textContent = '$0.00';
        proceedBtn.disabled = true;
    } else {
        selectedSeatsText.textContent = selectedSeats.join(', ');
        const total = selectedSeats.length * seatPrice;
        totalPrice.textContent = `$${total.toFixed(2)}`;
        proceedBtn.disabled = false;
    }
}

// Proceed to booking form
document.getElementById('proceed-btn').addEventListener('click', () => {
    document.getElementById('seat-selection').classList.add('hidden');
    document.getElementById('booking-form-section').classList.remove('hidden');
    document.getElementById('booking-form-section').scrollIntoView({ behavior: 'smooth' });
});

// Show seat selection
function showSeatSelection() {
    document.getElementById('booking-form-section').classList.add('hidden');
    document.getElementById('seat-selection').classList.remove('hidden');
    document.getElementById('seat-selection').scrollIntoView({ behavior: 'smooth' });
}

// Setup booking form
function setupBookingForm() {
    const form = document.getElementById('booking-form');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const customerName = document.getElementById('customer-name').value;
        const customerEmail = document.getElementById('customer-email').value;
        const customerPhone = document.getElementById('customer-phone').value;
        
        try {
            const response = await fetch(`${API_BASE}/bookings`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    showtime_id: selectedShowtime,
                    customer_name: customerName,
                    customer_email: customerEmail,
                    customer_phone: customerPhone,
                    seat_numbers: selectedSeats
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                showToast('Booking successful!', 'success');
                displayConfirmation(data.booking);
                form.reset();
            } else {
                showToast(data.error || 'Booking failed', 'error');
            }
        } catch (error) {
            showToast('Error processing booking', 'error');
            console.error('Error:', error);
        }
    });
}

// Display booking confirmation
function displayConfirmation(booking) {
    const confirmationDetails = document.getElementById('confirmation-details');
    
    confirmationDetails.innerHTML = `
        <div class="detail-row">
            <span class="label">Booking ID:</span>
            <span class="value">#${booking.id}</span>
        </div>
        <div class="detail-row">
            <span class="label">Movie:</span>
            <span class="value">${booking.movie_title}</span>
        </div>
        <div class="detail-row">
            <span class="label">Date:</span>
            <span class="value">${formatDate(booking.show_date)}</span>
        </div>
        <div class="detail-row">
            <span class="label">Time:</span>
            <span class="value">${booking.show_time}</span>
        </div>
        <div class="detail-row">
            <span class="label">Screen:</span>
            <span class="value">${booking.screen_name}</span>
        </div>
        <div class="detail-row">
            <span class="label">Seats:</span>
            <span class="value">${booking.seat_numbers}</span>
        </div>
        <div class="detail-row">
            <span class="label">Total Amount:</span>
            <span class="value">$${booking.total_amount}</span>
        </div>
        <div class="detail-row">
            <span class="label">Customer:</span>
            <span class="value">${booking.customer_name}</span>
        </div>
        <div style="margin-top: 1rem; padding: 1rem; background: rgba(70, 211, 105, 0.1); border-radius: 8px;">
            <strong>Note:</strong> Save your Booking ID (#${booking.id}) to view your booking details later.
        </div>
    `;
    
    showPage('confirmation');
}

// Lookup booking
async function lookupBooking() {
    const bookingId = document.getElementById('booking-id-input').value;
    
    if (!bookingId) {
        showToast('Please enter a booking ID', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/bookings/${bookingId}`);
        
        if (response.ok) {
            const booking = await response.json();
            displayBookingResult(booking);
        } else {
            const error = await response.json();
            showToast(error.error || 'Booking not found', 'error');
            document.getElementById('booking-result').innerHTML = '';
        }
    } catch (error) {
        showToast('Error looking up booking', 'error');
        console.error('Error:', error);
    }
}

// Display booking result
function displayBookingResult(booking) {
    const bookingResult = document.getElementById('booking-result');
    
    const statusBadge = booking.booking_status === 'confirmed' 
        ? '<span style="color: #46d369;">✓ Confirmed</span>'
        : '<span style="color: #e50914;">✗ Cancelled</span>';
    
    bookingResult.innerHTML = `
        <h3>Booking Details ${statusBadge}</h3>
        <div class="confirmation-details">
            <div class="detail-row">
                <span class="label">Booking ID:</span>
                <span class="value">#${booking.id}</span>
            </div>
            <div class="detail-row">
                <span class="label">Movie:</span>
                <span class="value">${booking.movie_title}</span>
            </div>
            <div class="detail-row">
                <span class="label">Genre:</span>
                <span class="value">${booking.genre}</span>
            </div>
            <div class="detail-row">
                <span class="label">Date:</span>
                <span class="value">${formatDate(booking.show_date)}</span>
            </div>
            <div class="detail-row">
                <span class="label">Time:</span>
                <span class="value">${booking.show_time}</span>
            </div>
            <div class="detail-row">
                <span class="label">Screen:</span>
                <span class="value">${booking.screen_name}</span>
            </div>
            <div class="detail-row">
                <span class="label">Seats:</span>
                <span class="value">${booking.seat_numbers}</span>
            </div>
            <div class="detail-row">
                <span class="label">Number of Seats:</span>
                <span class="value">${booking.num_seats}</span>
            </div>
            <div class="detail-row">
                <span class="label">Total Amount:</span>
                <span class="value">$${booking.total_amount}</span>
            </div>
            <div class="detail-row">
                <span class="label">Customer Name:</span>
                <span class="value">${booking.customer_name}</span>
            </div>
            <div class="detail-row">
                <span class="label">Email:</span>
                <span class="value">${booking.customer_email}</span>
            </div>
            <div class="detail-row">
                <span class="label">Phone:</span>
                <span class="value">${booking.customer_phone}</span>
            </div>
            <div class="detail-row">
                <span class="label">Booking Date:</span>
                <span class="value">${formatDateTime(booking.booking_date)}</span>
            </div>
        </div>
    `;
}

// Utility: Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        weekday: 'short', 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric' 
    });
}

// Utility: Format date and time
function formatDateTime(dateTimeString) {
    const date = new Date(dateTimeString);
    return date.toLocaleString('en-US', { 
        year: 'numeric', 
        month: 'short', 
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Show toast notification
function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.add('show');
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}
