import sqlite3, random
random.seed(42)
DB = "tickets.db"
conn = sqlite3.connect(DB)

cities = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Hyderabad', 'Kolkata', 'Jaipur', 'Pune', 'Goa', 'Agra', 'Lucknow', 'Varanasi', 'Chandigarh', 'Nashik', 'Surat', 'Aurangabad', 'Mysore', 'Coimbatore', 'Vijayawada', 'Bhubaneswar', 'Patna', 'Siliguri', 'Udaipur', 'Trichy', 'Madurai', 'Pondicherry']

def get_price(c1, c2):
    south = {"Chennai","Bangalore","Coimbatore","Mysore","Madurai","Trichy","Pondicherry","Vijayawada"}
    north = {"Delhi","Chandigarh","Lucknow","Varanasi","Agra","Jaipur"}
    west  = {"Mumbai","Pune","Goa","Nashik","Surat","Aurangabad"}
    east  = {"Kolkata","Bhubaneswar","Siliguri","Patna"}
    def region(c):
        if c in south: return "S"
        if c in north: return "N"
        if c in west:  return "W"
        if c in east:  return "E"
        return "C"
    r1, r2 = region(c1), region(c2)
    if r1 == r2: return random.choice([199,249,299,349,399])
    if {r1,r2} in [{"N","S"},{"E","W"}]: return random.choice([699,749,799,849,899])
    return random.choice([449,499,549,599,649,699])

def get_arrival(dep, hrs):
    h, m = int(dep.split(":")[0]), int(dep.split(":")[1])
    tot = h*60 + m + hrs*60
    return f"{(tot//60)%24:02d}:{tot%60:02d}"

def travel_hrs(price):
    if price <= 299: return random.randint(3,5)
    if price <= 499: return random.randint(5,8)
    if price <= 699: return random.randint(8,12)
    return random.randint(12,16)

def bus_type(price, dep):
    h = int(dep.split(":")[0])
    is_night = h >= 21 or h < 5
    is_eve = 17 <= h < 21
    if is_night and price > 600: return "Sleeper AC"
    if is_night: return "Sleeper"
    if is_eve and price > 450: return "Semi-Sleeper"
    if price > 700: return "Sleeper AC"
    if price > 500: return "Semi-Sleeper"
    return "Standard"

print("Clearing old routes...")
conn.execute("DELETE FROM routes")

routes = []
slots = ["06:30","13:00","19:00","23:00"]

for i, c1 in enumerate(cities):
    for j, c2 in enumerate(cities):
        if i >= j: continue
        price = get_price(c1, c2)
        hrs = travel_hrs(price)
        seats = random.choice([36,40,42,45,50])
        for dep in slots:
            arr = get_arrival(dep, hrs)
            btype = bus_type(price, dep)
            routes.append((c1, c2, dep, arr, price, seats, btype))
            routes.append((c2, c1, dep, arr, price, seats, btype))

conn.executemany("INSERT INTO routes (from_city,to_city,departure,arrival,price,seats,bus_type) VALUES (?,?,?,?,?,?,?)", routes)
conn.commit()
print(f"✅ {len(routes)} routes added!")
print(f"Cities: {len(cities)}, Pairs: {len(cities)*(len(cities)-1)//2}")
conn.close()