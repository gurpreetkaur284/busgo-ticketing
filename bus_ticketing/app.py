from flask import Flask, request, jsonify, render_template, session, redirect, url_for
from flask_cors import CORS
import sqlite3, uuid, datetime, random, string, hashlib

app = Flask(__name__)
app.secret_key = "busgo_admin_secret_2024"
CORS(app)
DB = "tickets.db"

# ─── DB ───────────────────────────────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS routes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_city TEXT NOT NULL, to_city TEXT NOT NULL,
            departure TEXT NOT NULL, arrival TEXT NOT NULL,
            price REAL NOT NULL, seats INTEGER NOT NULL, bus_type TEXT DEFAULT 'Standard'
        );
        CREATE TABLE IF NOT EXISTS tickets (
            id TEXT PRIMARY KEY, route_id INTEGER NOT NULL,
            passenger TEXT NOT NULL, email TEXT NOT NULL, phone TEXT NOT NULL,
            seat_no TEXT NOT NULL, journey_date TEXT NOT NULL,
            boarding_point TEXT DEFAULT 'Main Bus Stand',
            boarding_time TEXT,
            status TEXT DEFAULT 'pending', payment_id TEXT, amount REAL, booked_at TEXT,
            FOREIGN KEY (route_id) REFERENCES routes(id)
        );
        CREATE TABLE IF NOT EXISTS payments (
            id TEXT PRIMARY KEY, ticket_id TEXT NOT NULL, method TEXT NOT NULL,
            card_last4 TEXT, upi_id TEXT, amount REAL NOT NULL,
            status TEXT DEFAULT 'pending', created_at TEXT,
            FOREIGN KEY (ticket_id) REFERENCES tickets(id)
        );
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            phone TEXT, password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS boarding_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            route_id INTEGER NOT NULL,
            point_name TEXT NOT NULL,
            time TEXT NOT NULL,
            landmark TEXT,
            FOREIGN KEY (route_id) REFERENCES routes(id)
        );
    """)

    # Seed routes
    if db.execute("SELECT COUNT(*) FROM routes").fetchone()[0] == 0:
        routes = [
            # DELHI (Morning/Afternoon/Evening/Night)
            ("Delhi","Mumbai","06:00","22:00",899,40,"Sleeper AC"),
            ("Delhi","Mumbai","14:00","06:00",849,40,"Semi-Sleeper"),
            ("Delhi","Mumbai","18:30","10:30",799,36,"Sleeper"),
            ("Delhi","Mumbai","22:30","14:30",929,40,"Sleeper AC"),
            ("Delhi","Jaipur","06:30","10:30",349,45,"Standard"),
            ("Delhi","Jaipur","13:00","17:00",299,45,"Standard"),
            ("Delhi","Jaipur","17:30","21:30",329,45,"Standard"),
            ("Delhi","Jaipur","23:00","03:00",279,40,"Semi-Sleeper"),
            ("Delhi","Agra","07:00","10:00",249,50,"Standard"),
            ("Delhi","Agra","12:00","15:00",229,50,"Standard"),
            ("Delhi","Agra","17:00","20:00",249,50,"Standard"),
            ("Delhi","Agra","22:00","01:00",199,45,"Standard"),
            ("Delhi","Chandigarh","06:00","10:00",299,45,"Standard"),
            ("Delhi","Chandigarh","13:30","17:30",279,45,"Standard"),
            ("Delhi","Chandigarh","18:00","22:00",299,45,"Standard"),
            ("Delhi","Chandigarh","23:00","03:00",249,40,"Semi-Sleeper"),
            ("Delhi","Lucknow","07:00","13:00",449,40,"Standard"),
            ("Delhi","Lucknow","15:00","21:00",429,40,"Standard"),
            ("Delhi","Lucknow","19:00","01:00",499,40,"Semi-Sleeper"),
            ("Delhi","Lucknow","23:00","05:00",599,40,"Sleeper AC"),
            # MUMBAI
            ("Mumbai","Pune","06:00","09:00",199,50,"Standard"),
            ("Mumbai","Pune","12:30","15:30",179,50,"Standard"),
            ("Mumbai","Pune","17:00","20:00",199,50,"Standard"),
            ("Mumbai","Pune","23:00","02:00",149,45,"Standard"),
            ("Mumbai","Goa","06:30","18:30",649,40,"Standard"),
            ("Mumbai","Goa","14:00","02:00",699,36,"Semi-Sleeper"),
            ("Mumbai","Goa","18:00","06:00",749,36,"Sleeper"),
            ("Mumbai","Goa","22:00","10:00",799,36,"Sleeper AC"),
            ("Mumbai","Nashik","07:00","10:30",249,45,"Standard"),
            ("Mumbai","Nashik","13:00","16:30",229,45,"Standard"),
            ("Mumbai","Nashik","17:30","21:00",249,45,"Standard"),
            ("Mumbai","Nashik","23:00","02:30",199,40,"Standard"),
            ("Mumbai","Surat","06:00","10:00",349,50,"Standard"),
            ("Mumbai","Surat","13:00","17:00",329,50,"Standard"),
            ("Mumbai","Surat","18:30","22:30",349,50,"Standard"),
            ("Mumbai","Surat","23:30","03:30",299,45,"Standard"),
            ("Mumbai","Aurangabad","06:30","12:30",399,40,"Standard"),
            ("Mumbai","Aurangabad","15:00","21:00",379,40,"Standard"),
            ("Mumbai","Aurangabad","19:00","01:00",449,40,"Semi-Sleeper"),
            ("Mumbai","Aurangabad","23:00","05:00",499,40,"Sleeper"),
            # BANGALORE
            ("Bangalore","Chennai","06:00","12:00",549,40,"Standard"),
            ("Bangalore","Chennai","13:00","19:00",499,40,"Standard"),
            ("Bangalore","Chennai","19:00","01:00",599,40,"Semi-Sleeper"),
            ("Bangalore","Chennai","23:00","05:00",649,40,"Sleeper"),
            ("Bangalore","Hyderabad","06:00","14:00",449,45,"Standard"),
            ("Bangalore","Hyderabad","12:00","20:00",429,45,"Standard"),
            ("Bangalore","Hyderabad","17:00","01:00",499,40,"Semi-Sleeper"),
            ("Bangalore","Hyderabad","22:00","06:00",549,40,"Sleeper AC"),
            ("Bangalore","Mysore","06:30","09:00",199,50,"Standard"),
            ("Bangalore","Mysore","13:00","15:30",179,50,"Standard"),
            ("Bangalore","Mysore","17:00","19:30",199,50,"Standard"),
            ("Bangalore","Mysore","22:30","01:00",149,45,"Standard"),
            ("Bangalore","Goa","06:00","17:00",599,40,"Standard"),
            ("Bangalore","Goa","14:00","01:00",649,36,"Semi-Sleeper"),
            ("Bangalore","Goa","19:00","06:00",699,36,"Sleeper"),
            ("Bangalore","Goa","23:00","10:00",749,36,"Sleeper AC"),
            ("Bangalore","Coimbatore","06:30","13:30",349,40,"Standard"),
            ("Bangalore","Coimbatore","14:00","21:00",329,40,"Standard"),
            ("Bangalore","Coimbatore","19:30","02:30",399,40,"Semi-Sleeper"),
            ("Bangalore","Coimbatore","23:00","06:00",449,40,"Sleeper"),
            # CHENNAI
            ("Chennai","Coimbatore","06:00","12:00",399,50,"Standard"),
            ("Chennai","Coimbatore","13:30","19:30",379,50,"Standard"),
            ("Chennai","Coimbatore","18:00","00:00",399,45,"Semi-Sleeper"),
            ("Chennai","Coimbatore","23:00","05:00",449,40,"Sleeper"),
            ("Chennai","Madurai","06:30","13:30",449,40,"Standard"),
            ("Chennai","Madurai","14:00","21:00",429,40,"Standard"),
            ("Chennai","Madurai","19:00","02:00",479,40,"Semi-Sleeper"),
            ("Chennai","Madurai","23:00","06:00",499,40,"Sleeper"),
            ("Chennai","Pondicherry","07:00","10:00",199,50,"Standard"),
            ("Chennai","Pondicherry","13:00","16:00",179,50,"Standard"),
            ("Chennai","Pondicherry","17:30","20:30",199,50,"Standard"),
            ("Chennai","Pondicherry","22:00","01:00",149,45,"Standard"),
            ("Chennai","Trichy","07:00","13:00",399,45,"Standard"),
            ("Chennai","Trichy","14:00","20:00",379,45,"Standard"),
            ("Chennai","Trichy","19:00","01:00",429,40,"Semi-Sleeper"),
            ("Chennai","Trichy","23:00","05:00",449,40,"Sleeper"),
            # HYDERABAD
            ("Hyderabad","Vijayawada","06:00","11:00",299,50,"Standard"),
            ("Hyderabad","Vijayawada","13:00","18:00",279,50,"Standard"),
            ("Hyderabad","Vijayawada","17:30","22:30",299,50,"Standard"),
            ("Hyderabad","Vijayawada","23:00","04:00",249,45,"Standard"),
            ("Hyderabad","Bangalore","06:30","14:30",449,45,"Standard"),
            ("Hyderabad","Bangalore","14:00","22:00",429,45,"Standard"),
            ("Hyderabad","Bangalore","18:30","02:30",499,40,"Semi-Sleeper"),
            ("Hyderabad","Bangalore","23:00","07:00",549,40,"Sleeper AC"),
            ("Hyderabad","Chennai","07:00","15:00",499,40,"Standard"),
            ("Hyderabad","Chennai","14:00","22:00",479,40,"Standard"),
            ("Hyderabad","Chennai","19:00","03:00",529,40,"Semi-Sleeper"),
            ("Hyderabad","Chennai","23:00","07:00",549,40,"Sleeper"),
            ("Hyderabad","Mumbai","06:00","18:00",749,36,"Standard"),
            ("Hyderabad","Mumbai","14:00","02:00",799,36,"Semi-Sleeper"),
            ("Hyderabad","Mumbai","18:30","06:30",849,36,"Sleeper"),
            ("Hyderabad","Mumbai","23:00","11:00",899,36,"Sleeper AC"),
            ("Hyderabad","Pune","07:00","19:00",649,40,"Standard"),
            ("Hyderabad","Pune","15:00","03:00",699,40,"Semi-Sleeper"),
            ("Hyderabad","Pune","19:30","07:30",749,40,"Sleeper"),
            ("Hyderabad","Pune","23:30","11:30",799,40,"Sleeper AC"),
            # KOLKATA
            ("Kolkata","Bhubaneswar","06:00","12:00",449,42,"Standard"),
            ("Kolkata","Bhubaneswar","13:30","19:30",429,42,"Standard"),
            ("Kolkata","Bhubaneswar","18:00","00:00",449,42,"Standard"),
            ("Kolkata","Bhubaneswar","23:00","05:00",399,40,"Semi-Sleeper"),
            ("Kolkata","Patna","06:30","14:30",499,45,"Standard"),
            ("Kolkata","Patna","14:00","22:00",479,45,"Standard"),
            ("Kolkata","Patna","19:00","03:00",499,45,"Semi-Sleeper"),
            ("Kolkata","Patna","23:00","07:00",529,40,"Sleeper"),
            ("Kolkata","Siliguri","07:00","15:00",549,40,"Standard"),
            ("Kolkata","Siliguri","15:00","23:00",529,40,"Standard"),
            ("Kolkata","Siliguri","19:30","03:30",579,40,"Semi-Sleeper"),
            ("Kolkata","Siliguri","23:30","07:30",599,40,"Sleeper"),
            # JAIPUR
            ("Jaipur","Delhi","06:00","10:00",349,50,"Standard"),
            ("Jaipur","Delhi","13:00","17:00",329,50,"Standard"),
            ("Jaipur","Delhi","17:30","21:30",349,50,"Standard"),
            ("Jaipur","Delhi","23:00","03:00",299,45,"Standard"),
            ("Jaipur","Agra","06:30","10:30",249,45,"Standard"),
            ("Jaipur","Agra","13:00","17:00",229,45,"Standard"),
            ("Jaipur","Agra","17:00","21:00",249,45,"Standard"),
            ("Jaipur","Agra","23:00","03:00",199,40,"Standard"),
            ("Jaipur","Udaipur","06:00","12:00",299,45,"Standard"),
            ("Jaipur","Udaipur","13:30","19:30",279,45,"Standard"),
            ("Jaipur","Udaipur","18:00","00:00",299,45,"Standard"),
            ("Jaipur","Udaipur","23:00","05:00",249,40,"Semi-Sleeper"),
            # PUNE
            ("Pune","Mumbai","06:00","09:00",199,50,"Standard"),
            ("Pune","Mumbai","13:00","16:00",179,50,"Standard"),
            ("Pune","Mumbai","17:30","20:30",199,50,"Standard"),
            ("Pune","Mumbai","23:00","02:00",149,45,"Standard"),
            ("Pune","Goa","07:00","19:00",549,36,"Standard"),
            ("Pune","Goa","15:00","03:00",599,36,"Semi-Sleeper"),
            ("Pune","Goa","19:30","07:30",649,36,"Sleeper"),
            ("Pune","Goa","23:30","11:30",699,36,"Sleeper AC"),
            ("Pune","Nashik","07:00","10:00",199,50,"Standard"),
            ("Pune","Nashik","14:00","17:00",179,50,"Standard"),
            ("Pune","Nashik","18:00","21:00",199,50,"Standard"),
            ("Pune","Nashik","23:00","02:00",149,45,"Standard"),
            # GOA
            ("Goa","Mumbai","06:30","18:30",649,40,"Standard"),
            ("Goa","Mumbai","14:00","02:00",699,36,"Semi-Sleeper"),
            ("Goa","Mumbai","18:00","06:00",749,36,"Sleeper"),
            ("Goa","Mumbai","23:00","11:00",799,36,"Sleeper AC"),
            ("Goa","Bangalore","07:00","18:00",599,40,"Standard"),
            ("Goa","Bangalore","15:00","02:00",649,40,"Semi-Sleeper"),
            ("Goa","Bangalore","19:00","06:00",699,40,"Sleeper"),
            ("Goa","Bangalore","23:00","10:00",749,40,"Sleeper AC"),
            # RETURN ROUTES
            ("Agra","Delhi","07:00","10:00",249,45,"Standard"),
            ("Agra","Delhi","14:00","17:00",229,45,"Standard"),
            ("Agra","Delhi","18:00","21:00",249,45,"Standard"),
            ("Agra","Delhi","23:00","02:00",199,40,"Standard"),
            ("Agra","Jaipur","07:30","11:30",249,45,"Standard"),
            ("Agra","Jaipur","14:30","18:30",229,45,"Standard"),
            ("Agra","Jaipur","19:00","23:00",249,45,"Standard"),
            ("Lucknow","Delhi","07:00","13:00",449,40,"Standard"),
            ("Lucknow","Delhi","15:00","21:00",429,40,"Standard"),
            ("Lucknow","Delhi","19:00","01:00",499,40,"Semi-Sleeper"),
            ("Lucknow","Delhi","23:00","05:00",599,40,"Sleeper AC"),
            ("Lucknow","Varanasi","07:00","12:00",299,45,"Standard"),
            ("Lucknow","Varanasi","14:00","19:00",279,45,"Standard"),
            ("Lucknow","Varanasi","19:00","00:00",299,45,"Standard"),
            ("Varanasi","Lucknow","07:30","12:30",299,45,"Standard"),
            ("Varanasi","Lucknow","15:00","20:00",279,45,"Standard"),
            ("Varanasi","Lucknow","19:30","00:30",299,45,"Standard"),
            ("Coimbatore","Chennai","06:30","12:30",399,40,"Standard"),
            ("Coimbatore","Chennai","14:00","20:00",379,40,"Standard"),
            ("Coimbatore","Chennai","18:30","00:30",399,40,"Semi-Sleeper"),
            ("Coimbatore","Chennai","23:30","05:30",449,40,"Sleeper"),
            ("Coimbatore","Bangalore","07:00","14:00",349,40,"Standard"),
            ("Coimbatore","Bangalore","15:00","22:00",329,40,"Standard"),
            ("Coimbatore","Bangalore","19:30","02:30",399,40,"Semi-Sleeper"),
            ("Coimbatore","Bangalore","23:30","06:30",449,40,"Sleeper"),
            ("Vijayawada","Hyderabad","07:00","12:00",299,50,"Standard"),
            ("Vijayawada","Hyderabad","14:00","19:00",279,50,"Standard"),
            ("Vijayawada","Hyderabad","18:30","23:30",299,50,"Standard"),
            ("Vijayawada","Hyderabad","23:00","04:00",249,45,"Standard"),
            ("Vijayawada","Chennai","07:00","15:00",499,40,"Standard"),
            ("Vijayawada","Chennai","14:30","22:30",479,40,"Standard"),
            ("Vijayawada","Chennai","19:00","03:00",529,40,"Semi-Sleeper"),
            ("Vijayawada","Chennai","23:00","07:00",549,40,"Sleeper"),
            ("Bhubaneswar","Kolkata","07:00","13:00",449,42,"Standard"),
            ("Bhubaneswar","Kolkata","14:30","20:30",429,42,"Standard"),
            ("Bhubaneswar","Kolkata","19:00","01:00",449,42,"Semi-Sleeper"),
            ("Mysore","Bangalore","06:00","08:30",199,50,"Standard"),
            ("Mysore","Bangalore","13:00","15:30",179,50,"Standard"),
            ("Mysore","Bangalore","17:30","20:00",199,50,"Standard"),
            ("Mysore","Bangalore","22:30","01:00",149,45,"Standard"),
            ("Chandigarh","Delhi","06:30","10:30",299,45,"Standard"),
            ("Chandigarh","Delhi","13:00","17:00",279,45,"Standard"),
            ("Chandigarh","Delhi","18:00","22:00",299,45,"Standard"),
            ("Chandigarh","Delhi","23:00","03:00",249,40,"Standard"),
            ("Nashik","Mumbai","06:30","10:00",249,45,"Standard"),
            ("Nashik","Mumbai","13:00","16:30",229,45,"Standard"),
            ("Nashik","Mumbai","17:30","21:00",249,45,"Standard"),
            ("Nashik","Mumbai","23:00","02:30",199,40,"Standard"),
            ("Udaipur","Jaipur","07:00","13:00",299,45,"Standard"),
            ("Udaipur","Jaipur","14:30","20:30",279,45,"Standard"),
            ("Udaipur","Jaipur","19:00","01:00",299,45,"Standard"),
            ("Patna","Kolkata","07:00","15:00",499,45,"Standard"),
            ("Patna","Kolkata","15:00","23:00",479,45,"Standard"),
            ("Patna","Kolkata","20:00","04:00",499,45,"Semi-Sleeper"),
            ("Surat","Mumbai","06:00","10:00",349,50,"Standard"),
            ("Surat","Mumbai","13:30","17:30",329,50,"Standard"),
            ("Surat","Mumbai","18:00","22:00",349,50,"Standard"),
            ("Surat","Mumbai","23:00","03:00",299,45,"Standard"),
        ]

        db.executemany(
            "INSERT INTO routes (from_city,to_city,departure,arrival,price,seats,bus_type) VALUES (?,?,?,?,?,?,?)",
            routes
        )

    # Seed boarding points for each route
    if db.execute("SELECT COUNT(*) FROM boarding_points").fetchone()[0] == 0:
        routes_list = db.execute("SELECT id, from_city, to_city, departure FROM routes").fetchall()
        bp_data = []

        # City-wise boarding points
        city_points = {
            "Delhi":      [("ISBT Kashmere Gate","05:30","Near Metro Station"), ("Anand Vihar ISBT","05:45","Opposite Anand Vihar Metro"), ("Dhaula Kuan","06:00","Near Army HQ"), ("Sarai Kale Khan","06:15","Near Nizamuddin")],
            "Mumbai":     [("Dadar Bus Stand","06:00","Near Dadar Station"), ("Borivali BEST","06:15","SV Road Borivali"), ("Thane Bus Stand","06:30","Near Thane Station"), ("Kurla Terminal","06:45","LBS Marg Kurla")],
            "Bangalore":  [("Majestic Bus Terminal","05:45","Kempegowda Bus Station"), ("Silk Board","06:00","Near Silk Board Junction"), ("Electronic City","06:15","Hosur Road"), ("Marathahalli","06:30","Old Airport Road")],
            "Chennai":    [("CMBT Koyambedu","05:30","Chennai Mofussil Bus Terminus"), ("Tambaram","05:45","Near Tambaram Station"), ("Guindy","06:00","Near Guindy Metro"), ("Broadway","06:15","Near High Court")],
            "Hyderabad":  [("MGBS Imlibun","05:30","Mahatma Gandhi Bus Station"), ("LB Nagar","05:45","Near LB Nagar Metro"), ("JNBS Jubilee Hills","06:00","Road No. 3"), ("Secunderabad","06:15","Near Clock Tower")],
            "Kolkata":    [("Esplanade","05:30","Near Victoria Memorial"), ("Howrah","05:45","Near Howrah Station"), ("Salt Lake","06:00","Sector V"), ("Ultadanga","06:15","VIP Road")],
            "Jaipur":     [("Sindhi Camp","05:30","Central Bus Stand"), ("Narayan Singh Circle","05:45","Near Civil Lines"), ("200 Feet Bypass","06:00","Near Jagatpura"), ("Tonk Road","06:15","Near Durgapura")],
            "Pune":       [("Shivajinagar","05:30","Near FC Road"), ("Swargate","05:45","Central Bus Stand"), ("Katraj","06:00","Near Katraj Chowk"), ("Wakad","06:15","Near Hinjewadi")],
            "Goa":        [("Panjim KTC","05:30","Kadamba Bus Terminal"), ("Margao","05:45","South Goa Bus Stand"), ("Mapusa","06:00","North Goa"), ("Calangute","06:15","Near Beach Road")],
            "Agra":       [("ISBT Agra","05:30","Near Agra Fort"), ("Idgah Bus Stand","05:45","Near Taj Mahal"), ("Sikandra","06:00","Near Akbar Tomb"), ("Fatehabad Road","06:15","Near Hotel Area")],
            "Lucknow":    [("Alambagh UPSRTC","05:30","Near Alambagh Metro"), ("Charbagh","05:45","Near Railway Station"), ("Hazratganj","06:00","Near Central Lucknow"), ("Amausi","06:15","Near Airport")],
            "Varanasi":   [("Varanasi Bus Stand","05:30","Near Cantt Station"), ("Sarnath","05:45","Near Sarnath Temple"), ("Lanka","06:00","Near BHU"), ("Godowlia","06:15","Near Ghats")],
            "Chandigarh": [("ISBT 43","05:30","Sector 43 Bus Stand"), ("Sector 17","05:45","Near City Center"), ("Manimajra","06:00","Near IT Park"), ("Panchkula","06:15","Near Sector 12")],
            "Nashik":     [("CBS Nashik","05:30","Central Bus Stand"), ("Gangapur Road","05:45","Near Gangapur Dam"), ("Dwarka","06:00","Mumbai Naka"), ("Adgaon","06:15","Near Old Nashik")],
            "Surat":      [("Surat GSRTC","05:30","Central Bus Stand"), ("Udhna","05:45","Near Railway Station"), ("Adajan","06:00","Near Pal Area"), ("Sachin","06:15","Near GIDC")],
            "Aurangabad": [("CBS Aurangabad","05:30","Central Bus Stand"), ("Cidco","05:45","Near N-6"), ("Garkheda","06:00","Near Aurangabad Station"), ("Paithan Road","06:15","Near Airport")],
            "Mysore":     [("KSRTC Mysore","05:30","Central Bus Stand"), ("Nazarbad","05:45","Near Mysore Palace"), ("Bannimantap","06:00","Near Ring Road"), ("Vijayanagar","06:15","Near 4th Stage")],
            "Coimbatore": [("TNSTC Ukkadam","05:30","Central Bus Stand"), ("Gandhipuram","05:45","Near Town Hall"), ("Singanallur","06:00","Near Tidel Park"), ("Peelamedu","06:15","Near Airport")],
            "Vijayawada": [("Pandit Nehru Bus Stand","05:30","Central Bus Stand"), ("Governorpet","05:45","Near Railway Station"), ("Benz Circle","06:00","Near MG Road"), ("Auto Nagar","06:15","Near APSRTC Depot")],
            "Bhubaneswar":[("Baramunda OSRTC","05:30","Central Bus Stand"), ("Rasulgarh","05:45","Near Rasulgarh Square"), ("Saheed Nagar","06:00","Near Mancheswar"), ("Airport Square","06:15","Near Bhubaneswar Airport")],
            "Patna":      [("Patna BSRTC","05:30","Gandhi Maidan"), ("Mithapur","05:45","Near Mithapur Stand"), ("Danapur","06:00","Near Danapur Station"), ("Boring Road","06:15","Near Boring Canal")],
            "Siliguri":   [("Siliguri Junction","05:30","Near NJP Station"), ("Bagdogra","05:45","Near Airport"), ("Sevoke More","06:00","Near Sevoke Road"), ("Matigara","06:15","Near NH10")],
            "Udaipur":    [("RSRTC Udaipur","05:30","Central Bus Stand"), ("Chetak Circle","05:45","Near City Palace Road"), ("Hiran Magri","06:00","Sector 11"), ("Pratap Nagar","06:15","Near Bus Depot")],
            "Trichy":     [("SETC Trichy","05:30","Central Bus Stand"), ("Chatram Bus Stand","05:45","Near Hospital"), ("Ariyamangalam","06:00","Near Ring Road"), ("Thillai Nagar","06:15","Near Bus Stand")],
            "Madurai":    [("Mattuthavani Bus Stand","05:30","Central Bus Stand"), ("Periyar Bus Stand","05:45","Near Railway Station"), ("Arappalayam","06:00","Near BSNL"), ("Tallakulam","06:15","Near Town Hall")],
            "Pondicherry":[("Pondicherry Bus Stand","05:30","Near MG Road"), ("Villianur","05:45","Near Villianur Junction"), ("Mudaliarpet","06:00","Near ECR"), ("Reddiarpalayam","06:15","Near Ring Road")],
        }

        for route in routes_list:
            rid = route["id"]
            from_city = route["from_city"]
            dep_time = route["departure"]
            dep_h, dep_m = int(dep_time.split(":")[0]), int(dep_time.split(":")[1])

            points = city_points.get(from_city, [
                (from_city + " Bus Stand", dep_time, "Main Bus Stand"),
                (from_city + " Railway Station", f"{(dep_h+0)%24:02d}:{dep_m:02d}", "Near Railway Station"),
                (from_city + " City Center", f"{(dep_h+0)%24:02d}:{(dep_m+15)%60:02d}", "City Center"),
            ])

            for idx, (name, _, landmark) in enumerate(points):
                # Stagger pickup times based on departure
                pickup_h = dep_h
                pickup_m = dep_m + idx * 10
                if pickup_m >= 60:
                    pickup_h = (pickup_h + 1) % 24
                    pickup_m -= 60
                pickup_time = f"{pickup_h:02d}:{pickup_m:02d}"
                bp_data.append((rid, name, pickup_time, landmark))

        db.executemany("INSERT INTO boarding_points (route_id, point_name, time, landmark) VALUES (?,?,?,?)", bp_data)
        db.commit()
        print(f"Boarding points seeded: {len(bp_data)}")

    # Seed default admin
    if db.execute("SELECT COUNT(*) FROM admins").fetchone()[0] == 0:
        db.execute("INSERT INTO admins (username,password) VALUES (?,?)", ("admin", hash_pw("preet@1814")))

    # Seed demo users
    if db.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        now = datetime.datetime.now().isoformat()
        demo_users = [
            ("Rahul Sharma", "rahul@email.com", "9876543210", hash_pw("rahul123")),
            ("Priya Singh",  "priya@email.com", "9812345678", hash_pw("priya123")),
            ("Amit Kumar",   "amit@email.com",  "9898989898", hash_pw("amit123")),
        ]
        for u in demo_users:
            try:
                db.execute("INSERT INTO users (name,email,phone,password,created_at) VALUES (?,?,?,?,?)", (*u, now))
            except:
                pass

    # Migration: add missing columns if they don't exist
    try:
        db.execute("ALTER TABLE tickets ADD COLUMN boarding_point TEXT DEFAULT 'Main Bus Stand'")
        db.commit()
        print("Migration: boarding_point column added")
    except: pass
    try:
        db.execute("ALTER TABLE tickets ADD COLUMN boarding_time TEXT")
        db.commit()
        print("Migration: boarding_time column added")
    except: pass

    db.commit()
    db.close()

# ─── Helper ───────────────────────────────────────────────────────────────────
def random_seat():
    return f"{random.randint(1,10)}{random.choice(['A','B','C','D'])}"

def pnr():
    return "BT" + "".join(random.choices(string.digits, k=8))

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "admin" not in session:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return decorated

# ─── User Routes ──────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/cities")
def cities():
    db = get_db()
    rows = db.execute("SELECT DISTINCT from_city FROM routes UNION SELECT DISTINCT to_city FROM routes ORDER BY 1").fetchall()
    db.close()
    return jsonify([r[0] for r in rows])

@app.route("/api/search")
def search():
    frm, to = request.args.get("from",""), request.args.get("to","")
    db = get_db()
    rows = db.execute("SELECT * FROM routes WHERE LOWER(from_city)=LOWER(?) AND LOWER(to_city)=LOWER(?)",(frm,to)).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/seats/<int:route_id>")
def get_seats(route_id):
    db = get_db()
    route = db.execute("SELECT * FROM routes WHERE id=?", (route_id,)).fetchone()
    if not route:
        db.close()
        return jsonify({"error": "Route not found"}), 404
    booked = db.execute(
        "SELECT seat_no FROM tickets WHERE route_id=? AND status IN ('pending','confirmed')",
        (route_id,)
    ).fetchall()
    booked_seats = [r["seat_no"] for r in booked]
    db.close()
    return jsonify({"total_seats": route["seats"], "booked_seats": booked_seats, "bus_type": route["bus_type"]})

@app.route("/api/search/indirect")
def search_indirect():
    frm = request.args.get("from","")
    to  = request.args.get("to","")
    db  = get_db()
    all_routes = db.execute("SELECT * FROM routes").fetchall()
    all_routes = [dict(r) for r in all_routes]
    db.close()

    from_map = {}
    for r in all_routes:
        fc = r["from_city"]
        if fc not in from_map:
            from_map[fc] = []
        from_map[fc].append(r)

    results = []
    if frm in from_map:
        for leg1 in from_map[frm]:
            mid = leg1["to_city"]
            if mid == to: continue
            if mid in from_map:
                for leg2 in from_map[mid]:
                    if leg2["to_city"] == to:
                        results.append({
                            "type": "indirect", "stops": 1,
                            "legs": [leg1, leg2],
                            "from_city": frm, "to_city": to,
                            "via": [mid],
                            "total_price": leg1["price"] + leg2["price"],
                            "departure": leg1["departure"],
                            "arrival": leg2["arrival"],
                            "route_summary": f"{frm} → {mid} → {to}"
                        })

    if len(results) < 3 and frm in from_map:
        for leg1 in from_map[frm]:
            mid1 = leg1["to_city"]
            if mid1 == to: continue
            if mid1 in from_map:
                for leg2 in from_map[mid1]:
                    mid2 = leg2["to_city"]
                    if mid2 == to or mid2 == frm: continue
                    if mid2 in from_map:
                        for leg3 in from_map[mid2]:
                            if leg3["to_city"] == to:
                                results.append({
                                    "type": "indirect", "stops": 2,
                                    "legs": [leg1, leg2, leg3],
                                    "from_city": frm, "to_city": to,
                                    "via": [mid1, mid2],
                                    "total_price": leg1["price"] + leg2["price"] + leg3["price"],
                                    "departure": leg1["departure"],
                                    "arrival": leg3["arrival"],
                                    "route_summary": f"{frm} → {mid1} → {mid2} → {to}"
                                })
                                if len(results) >= 5: break
                    if len(results) >= 5: break
            if len(results) >= 5: break

    results.sort(key=lambda x: x["total_price"])
    return jsonify(results[:5])

@app.route("/api/book", methods=["POST"])
def book():
    d = request.json
    db = get_db()
    route = db.execute("SELECT * FROM routes WHERE id=?",(d["route_id"],)).fetchone()
    if not route:
        db.close()
        return jsonify({"error":"Route not found"}),404
    seats = d.get("seats") or ([d.get("seat_no")] if d.get("seat_no") else [random_seat()])
    if len(seats) > 20:
        db.close()
        return jsonify({"error":"Maximum 20 seats book kar sakte hain"}),400
    # Validate journey date - max 2 months ahead
    from datetime import date, timedelta
    try:
        journey = datetime.datetime.strptime(d["journey_date"], "%Y-%m-%d").date()
        today = datetime.date.today()
        max_date = today.replace(month=today.month + 2) if today.month <= 10 else today.replace(year=today.year+1, month=today.month-10)
        if journey < today:
            db.close()
            return jsonify({"error": "Aaj se pehle ki date select nahi kar sakte!"}), 400
        if (journey - today).days > 62:
            db.close()
            return jsonify({"error": "Sirf 2 mahine aage tak booking ho sakti hai!"}), 400
    except:
        pass

    now = datetime.datetime.now().isoformat()
    tickets = []
    total_amount = 0
    for seat in seats:
        existing = db.execute(
            "SELECT id FROM tickets WHERE route_id=? AND seat_no=? AND journey_date=? AND status IN ('pending','confirmed')",
            (d["route_id"], seat, d["journey_date"])
        ).fetchone()
        if existing:
            db.close()
            return jsonify({"error": f"Seat {seat} already booked! Dusri seat chuno."}), 400
        tid = pnr()
        boarding_point = d.get("boarding_point", "Main Bus Stand")
        boarding_time  = d.get("boarding_time", route["departure"])
        db.execute(
            "INSERT INTO tickets (id,route_id,passenger,email,phone,seat_no,journey_date,boarding_point,boarding_time,status,amount,booked_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (tid, d["route_id"], d["passenger"], d["email"], d["phone"], seat, d["journey_date"], boarding_point, boarding_time, "pending", route["price"], now)
        )
        tickets.append({"ticket_id": tid, "seat": seat, "amount": route["price"]})
        total_amount += route["price"]
    db.commit(); db.close()
    return jsonify({"tickets": tickets, "total_amount": total_amount, "count": len(tickets)})

@app.route("/api/pay", methods=["POST"])
def pay():
    d = request.json
    db = get_db()
    method = d.get("method","card")
    now = datetime.datetime.now().isoformat()
    card_last4 = d.get("card_number","")[-4:] if method=="card" else None
    upi_id = d.get("upi_id") if method=="upi" else None
    ticket_ids = d.get("ticket_ids") or ([d.get("ticket_id")] if d.get("ticket_id") else [])
    confirmed = []
    total_amount = 0
    for tid in ticket_ids:
        ticket = db.execute("SELECT * FROM tickets WHERE id=?",(tid,)).fetchone()
        if not ticket: continue
        pid = "PAY"+uuid.uuid4().hex[:10].upper()
        db.execute("INSERT INTO payments (id,ticket_id,method,card_last4,upi_id,amount,status,created_at) VALUES (?,?,?,?,?,?,?,?)",
                   (pid,tid,method,card_last4,upi_id,ticket["amount"],"success",now))
        db.execute("UPDATE tickets SET status='confirmed',payment_id=? WHERE id=?",(pid,tid))
        confirmed.append({"ticket_id":tid,"payment_id":pid,"amount":ticket["amount"]})
        total_amount += ticket["amount"]
    db.commit(); db.close()
    return jsonify({"status":"success","confirmed":confirmed,"total_amount":total_amount,
                    "message":f"{len(confirmed)} ticket confirmed! Total: Rs.{total_amount}"})

@app.route("/api/ticket/<tid>")
def get_ticket(tid):
    db = get_db()
    row = db.execute("SELECT t.*,r.from_city,r.to_city,r.departure,r.arrival,r.bus_type FROM tickets t JOIN routes r ON t.route_id=r.id WHERE t.id=?",(tid,)).fetchone()
    db.close()
    return jsonify(dict(row)) if row else (jsonify({"error":"Not found"}),404)

@app.route("/api/tickets")
def all_tickets():
    db = get_db()
    rows = db.execute("SELECT t.*,r.from_city,r.to_city,r.departure,r.arrival,r.bus_type FROM tickets t JOIN routes r ON t.route_id=r.id ORDER BY t.booked_at DESC LIMIT 100").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/boarding-points/<int:route_id>")
def get_boarding_points(route_id):
    db = get_db()
    # First try by route_id
    rows = db.execute("SELECT * FROM boarding_points WHERE route_id=? ORDER BY time", (route_id,)).fetchall()
    if not rows:
        # Fallback: get city from route and fetch by city
        route = db.execute("SELECT from_city FROM routes WHERE id=?", (route_id,)).fetchone()
        if route:
            city = route["from_city"]
            rows = db.execute("SELECT * FROM boarding_points WHERE point_name LIKE ? OR landmark LIKE ? ORDER BY time",
                            (f"%{city}%", f"%{city}%")).fetchall()
            if not rows:
                # Get any boarding points for this city from other routes
                city_routes = db.execute("SELECT id FROM routes WHERE from_city=? LIMIT 1", (city,)).fetchall()
                if city_routes:
                    rows = db.execute("SELECT * FROM boarding_points WHERE route_id=? ORDER BY time",
                                    (city_routes[0]["id"],)).fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/boarding-points/city/<city>")
def get_boarding_points_by_city(city):
    # Hardcoded city boarding points - always available
    city_points = {
        "Delhi":       [("ISBT Kashmere Gate","Near Metro Station"),("Anand Vihar ISBT","Opposite Anand Vihar Metro"),("Dhaula Kuan","Near Army HQ"),("Sarai Kale Khan","Near Nizamuddin")],
        "Mumbai":      [("Dadar Bus Stand","Near Dadar Station"),("Borivali BEST","SV Road Borivali"),("Thane Bus Stand","Near Thane Station"),("Kurla Terminal","LBS Marg Kurla")],
        "Bangalore":   [("Majestic Bus Terminal","Kempegowda Bus Station"),("Silk Board","Near Silk Board Junction"),("Electronic City","Hosur Road"),("Marathahalli","Old Airport Road")],
        "Chennai":     [("CMBT Koyambedu","Chennai Mofussil Bus Terminus"),("Tambaram","Near Tambaram Station"),("Guindy","Near Guindy Metro"),("Broadway","Near High Court")],
        "Hyderabad":   [("MGBS Imlibun","Mahatma Gandhi Bus Station"),("LB Nagar","Near LB Nagar Metro"),("JNBS Jubilee Hills","Road No. 3"),("Secunderabad","Near Clock Tower")],
        "Kolkata":     [("Esplanade","Near Victoria Memorial"),("Howrah","Near Howrah Station"),("Salt Lake","Sector V"),("Ultadanga","VIP Road")],
        "Jaipur":      [("Sindhi Camp","Central Bus Stand"),("Narayan Singh Circle","Near Civil Lines"),("200 Feet Bypass","Near Jagatpura"),("Tonk Road","Near Durgapura")],
        "Pune":        [("Shivajinagar","Near FC Road"),("Swargate","Central Bus Stand"),("Katraj","Near Katraj Chowk"),("Wakad","Near Hinjewadi")],
        "Goa":         [("Panjim KTC","Kadamba Bus Terminal"),("Margao","South Goa Bus Stand"),("Mapusa","North Goa"),("Calangute","Near Beach Road")],
        "Agra":        [("ISBT Agra","Near Agra Fort"),("Idgah Bus Stand","Near Taj Mahal"),("Sikandra","Near Akbar Tomb"),("Fatehabad Road","Near Hotel Area")],
        "Lucknow":     [("Alambagh UPSRTC","Near Alambagh Metro"),("Charbagh","Near Railway Station"),("Hazratganj","Near Central Lucknow"),("Amausi","Near Airport")],
        "Varanasi":    [("Varanasi Bus Stand","Near Cantt Station"),("Sarnath","Near Sarnath Temple"),("Lanka","Near BHU"),("Godowlia","Near Ghats")],
        "Chandigarh":  [("ISBT 43","Sector 43 Bus Stand"),("Sector 17","Near City Center"),("Manimajra","Near IT Park"),("Panchkula","Near Sector 12")],
        "Nashik":      [("CBS Nashik","Central Bus Stand"),("Gangapur Road","Near Gangapur Dam"),("Dwarka","Mumbai Naka"),("Adgaon","Near Old Nashik")],
        "Surat":       [("Surat GSRTC","Central Bus Stand"),("Udhna","Near Railway Station"),("Adajan","Near Pal Area"),("Sachin","Near GIDC")],
        "Aurangabad":  [("CBS Aurangabad","Central Bus Stand"),("Cidco","Near N-6"),("Garkheda","Near Aurangabad Station"),("Paithan Road","Near Airport")],
        "Mysore":      [("KSRTC Mysore","Central Bus Stand"),("Nazarbad","Near Mysore Palace"),("Bannimantap","Near Ring Road"),("Vijayanagar","Near 4th Stage")],
        "Coimbatore":  [("TNSTC Ukkadam","Central Bus Stand"),("Gandhipuram","Near Town Hall"),("Singanallur","Near Tidel Park"),("Peelamedu","Near Airport")],
        "Vijayawada":  [("Pandit Nehru Bus Stand","Central Bus Stand"),("Governorpet","Near Railway Station"),("Benz Circle","Near MG Road"),("Auto Nagar","Near APSRTC Depot")],
        "Bhubaneswar": [("Baramunda OSRTC","Central Bus Stand"),("Rasulgarh","Near Rasulgarh Square"),("Saheed Nagar","Near Mancheswar"),("Airport Square","Near Airport")],
        "Patna":       [("Patna BSRTC","Gandhi Maidan"),("Mithapur","Near Mithapur Stand"),("Danapur","Near Danapur Station"),("Boring Road","Near Boring Canal")],
        "Siliguri":    [("Siliguri Junction","Near NJP Station"),("Bagdogra","Near Airport"),("Sevoke More","Near Sevoke Road"),("Matigara","Near NH10")],
        "Udaipur":     [("RSRTC Udaipur","Central Bus Stand"),("Chetak Circle","Near City Palace Road"),("Hiran Magri","Sector 11"),("Pratap Nagar","Near Bus Depot")],
        "Trichy":      [("SETC Trichy","Central Bus Stand"),("Chatram Bus Stand","Near Hospital"),("Ariyamangalam","Near Ring Road"),("Thillai Nagar","Near Bus Stand")],
        "Madurai":     [("Mattuthavani Bus Stand","Central Bus Stand"),("Periyar Bus Stand","Near Railway Station"),("Arappalayam","Near BSNL"),("Tallakulam","Near Town Hall")],
        "Pondicherry": [("Pondicherry Bus Stand","Near MG Road"),("Villianur","Near Villianur Junction"),("Mudaliarpet","Near ECR"),("Reddiarpalayam","Near Ring Road")],
    }
    points = city_points.get(city, [
        (city + " Bus Stand", "Main Bus Stand"),
        (city + " Railway Station", "Near Railway Station"),
        (city + " City Center", "City Center"),
    ])
    result = [{"id": i+1, "route_id": 0, "point_name": p[0], "time": "00:00", "landmark": p[1]}
              for i, p in enumerate(points)]
    return jsonify(result)

@app.route("/api/cancel/<tid>", methods=["POST"])
def user_cancel_ticket(tid):
    db = get_db()
    ticket = db.execute("SELECT * FROM tickets WHERE id=?", (tid,)).fetchone()
    if not ticket: db.close(); return jsonify({"error":"Ticket nahi mila"}),404
    if ticket["status"] == "cancelled": db.close(); return jsonify({"error":"Pehle se cancel hai"}),400
    if ticket["status"] != "confirmed": db.close(); return jsonify({"error":"Sirf confirmed tickets cancel ho sakti hain"}),400
    refund = ticket["amount"]
    db.execute("UPDATE tickets SET status='cancelled' WHERE id=?", (tid,))
    db.commit(); db.close()
    return jsonify({"success":True,"refund_amount":refund,"message":f"Ticket cancel! Rs.{refund} refund 5-7 days mein aayega."})

@app.route("/api/register", methods=["POST"])
def register():
    d = request.json
    db = get_db()
    try:
        now = datetime.datetime.now().isoformat()
        db.execute("INSERT INTO users (name,email,phone,password,created_at) VALUES (?,?,?,?,?)",
                   (d["name"],d["email"],d.get("phone",""),hash_pw(d["password"]),now))
        db.commit(); db.close()
        return jsonify({"success":True,"message":"Registration successful!"})
    except Exception as e:
        db.close()
        return jsonify({"error":"Email already registered"}),400

@app.route("/api/login", methods=["POST"])
def login():
    d = request.json
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE email=? AND password=?",(d["email"],hash_pw(d["password"]))).fetchone()
    db.close()
    if user:
        return jsonify({"success":True,"name":user["name"],"email":user["email"],"phone":user["phone"] or ""})
    return jsonify({"error":"Invalid email or password"}),401

@app.route("/api/user/change-password", methods=["POST"])
def user_change_password():
    d = request.json
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE email=? AND password=?",(d["email"],hash_pw(d["old_password"]))).fetchone()
    if not user: db.close(); return jsonify({"error":"Current password galat hai"}),400
    db.execute("UPDATE users SET password=? WHERE email=?",(hash_pw(d["new_password"]),d["email"]))
    db.commit(); db.close()
    return jsonify({"success":True})

# ─── ADMIN ────────────────────────────────────────────────────────────────────
@app.route("/admin")
def admin_page():
    return render_template("admin.html")

@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    d = request.json
    db = get_db()
    adm = db.execute("SELECT * FROM admins WHERE username=? AND password=?",(d["username"],hash_pw(d["password"]))).fetchone()
    db.close()
    if adm:
        session["admin"] = d["username"]
        return jsonify({"success":True})
    return jsonify({"error":"Invalid credentials"}),401

@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.pop("admin",None)
    return jsonify({"success":True})

@app.route("/api/admin/stats")
@admin_required
def admin_stats():
    db = get_db()
    total_tickets = db.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    confirmed     = db.execute("SELECT COUNT(*) FROM tickets WHERE status='confirmed'").fetchone()[0]
    cancelled     = db.execute("SELECT COUNT(*) FROM tickets WHERE status='cancelled'").fetchone()[0]
    total_revenue = db.execute("SELECT COALESCE(SUM(amount),0) FROM tickets WHERE status='confirmed'").fetchone()[0]
    refunded      = db.execute("SELECT COALESCE(SUM(amount),0) FROM tickets WHERE status='cancelled'").fetchone()[0]
    total_routes  = db.execute("SELECT COUNT(*) FROM routes").fetchone()[0]
    total_users   = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    db.close()
    return jsonify({"total_tickets":total_tickets,"confirmed":confirmed,"cancelled":cancelled,
                    "total_revenue":total_revenue,"refunded":refunded,"net_revenue":total_revenue-refunded,
                    "total_routes":total_routes,"total_users":total_users})

@app.route("/api/admin/tickets")
@admin_required
def admin_tickets():
    db = get_db()
    rows = db.execute("SELECT t.*,r.from_city,r.to_city,r.departure,r.arrival,r.bus_type FROM tickets t JOIN routes r ON t.route_id=r.id ORDER BY t.booked_at DESC").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/admin/tickets/<tid>/cancel", methods=["POST"])
@admin_required
def admin_cancel_ticket(tid):
    db = get_db()
    db.execute("UPDATE tickets SET status='cancelled' WHERE id=?", (tid,))
    db.commit(); db.close()
    return jsonify({"success":True})

@app.route("/api/admin/routes")
@admin_required
def admin_routes():
    db = get_db()
    rows = db.execute("SELECT * FROM routes ORDER BY from_city,departure").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/admin/routes", methods=["POST"])
@admin_required
def admin_add_route():
    d = request.json
    db = get_db()
    db.execute("INSERT INTO routes (from_city,to_city,departure,arrival,price,seats,bus_type) VALUES (?,?,?,?,?,?,?)",
               (d["from_city"],d["to_city"],d["departure"],d["arrival"],float(d["price"]),int(d["seats"]),d["bus_type"]))
    db.commit(); db.close()
    return jsonify({"success":True,"message":"Route added!"})

@app.route("/api/admin/routes/<int:rid>", methods=["DELETE"])
@admin_required
def admin_delete_route(rid):
    db = get_db()
    db.execute("DELETE FROM routes WHERE id=?", (rid,))
    db.commit(); db.close()
    return jsonify({"success":True})

@app.route("/api/admin/users")
@admin_required
def admin_users():
    db = get_db()
    rows = db.execute("SELECT id,name,email,phone,password,role,created_at FROM users ORDER BY id").fetchall()
    db.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/admin/users/<int:uid>", methods=["DELETE"])
@admin_required
def admin_delete_user(uid):
    db = get_db()
    db.execute("DELETE FROM users WHERE id=?", (uid,))
    db.commit(); db.close()
    return jsonify({"success":True})

@app.route("/api/admin/change-password", methods=["POST"])
@admin_required
def change_admin_password():
    d = request.json
    db = get_db()
    adm = db.execute("SELECT * FROM admins WHERE username=? AND password=?",(session["admin"],hash_pw(d["old_password"]))).fetchone()
    if not adm: db.close(); return jsonify({"error":"Current password galat hai"}),400
    db.execute("UPDATE admins SET password=? WHERE username=?",(hash_pw(d["new_password"]),session["admin"]))
    db.commit(); db.close()
    return jsonify({"success":True,"message":"Password changed!"})

@app.route("/api/admin/indirect-routes")
@admin_required
def admin_indirect_routes():
    db = get_db()
    all_routes = db.execute("SELECT * FROM routes ORDER BY from_city").fetchall()
    all_routes = [dict(r) for r in all_routes]
    db.close()
    from_map = {}
    for r in all_routes:
        fc = r["from_city"]
        if fc not in from_map: from_map[fc] = []
        from_map[fc].append(r)
    connections = []
    for r1 in all_routes:
        mid = r1["to_city"]
        if mid in from_map:
            for r2 in from_map[mid]:
                connections.append({
                    "type":"1-stop","from_city":r1["from_city"],"to_city":r2["to_city"],
                    "via":[mid],
                    "legs":[{"from":r1["from_city"],"to":r1["to_city"],"dep":r1["departure"],"arr":r1["arrival"],"price":r1["price"],"type":r1["bus_type"],"id":r1["id"]},
                            {"from":r2["from_city"],"to":r2["to_city"],"dep":r2["departure"],"arr":r2["arrival"],"price":r2["price"],"type":r2["bus_type"],"id":r2["id"]}],
                    "total_price":r1["price"]+r2["price"],
                    "route_summary":f"{r1['from_city']} → {mid} → {r2['to_city']}"
                })
    connections.sort(key=lambda x:(x["from_city"],x["to_city"]))
    return jsonify(connections[:100])

if __name__=="__main__":
    init_db()
    print("\n🚌  BusGo running at http://127.0.0.1:5000")
    print("🔐  Admin panel: http://127.0.0.1:5000/admin")
    print("    Username: admin  |  Password: preet@1814\n")
    app.run(debug=True)