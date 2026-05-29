# 🚌 BusWala — Bus Ticketing System

## Project Structure
```
bus_ticketing/
├── app.py              # Flask Backend
├── requirements.txt    # Dependencies
├── templates/
│   └── index.html      # Main HTML Page
└── static/
    ├── css/
    │   └── style.css   # Styling
    └── js/
        └── app.js      # Frontend Logic
```

## Features
- 🔍 Bus search by city & date
- 🪑 Seat selection
- 👤 Passenger details form
- 💳 Multiple payment options:
  - Credit/Debit Card (with live card preview)
  - UPI (PhonePe, GPay, Paytm)
  - Net Banking
  - Wallet
- 🎟️ Booking confirmation with ticket
- 📋 Booking lookup by ID

## Installation

### Step 1: Python install karein (if not installed)
https://python.org/downloads

### Step 2: Dependencies install karein
```bash
cd bus_ticketing
pip install -r requirements.txt
```

### Step 3: App run karein
```bash
python app.py
```

### Step 4: Browser mein kholein
```
http://localhost:5000
```

## Demo Routes Available
- Delhi → Mumbai (₹1200)
- Delhi → Jaipur (₹500)
- Mumbai → Pune (₹350)
- Bangalore → Chennai (₹800)
- Delhi → Shimla (₹650)
- Mumbai → Goa (₹950)

## Test Card Details
- Card Number: Any 16-digit number (e.g., 4111 1111 1111 1111)
- Expiry: Any future date (e.g., 12/26)
- CVV: Any 3 digits (e.g., 123)

## Test UPI ID
- Any ID with @ (e.g., test@upi)
