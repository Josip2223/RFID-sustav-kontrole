from flask import Flask, request, jsonify, render_template, g
from flask_cors import CORS
import mysql.connector
import os
from datetime import datetime
import pytz

app = Flask(__name__)
CORS(app)

# --- Konfiguracija baze podataka za MySQL ---
DB_CONFIG = {
    'host': 'localhost',
    'user': 'app',
    'password': 'PURSprojekt1',
    'database': 'rfid_projekt'
}
# --- Kraj konfiguracije ---

LOCAL_TIMEZONE = pytz.timezone('Europe/Zagreb')  # Lokalna vremenska zona (Hrvatska)

# --- Upravljanje konekcijom s bazom ---
@app.before_request
def before_request_func():
    try:
        # Ovdje se spajamo na MySQL bazu i otvaramo konekciju
        g.connection = mysql.connector.connect(**DB_CONFIG)
        g.cursor = g.connection.cursor()
    except mysql.connector.Error as err:
        print(f"Greška pri spajanju na MySQL: {err}")
        pass

@app.after_request
def after_request_func(response):
    # Ovdje zatvaramo konekciju i spremamo promjene u bazu
    if hasattr(g, 'connection') and g.connection:
        try:
            g.connection.commit()      # Upisuje sve promjene u bazu podataka
            g.cursor.close()           # Zatvara kursor
            g.connection.close()       # Zatvara konekciju
        except mysql.connector.Error as err:
            print(f"Greška pri zatvaranju MySQL konekcije ili commitu: {err}")
    return response

# --- Pomoćna funkcija za formatiranje vremena ---
def format_time_for_display(db_timestamp_obj):
    try:
        # Pretvara MySQL datetime u lokalno vrijeme (Europe/Zagreb)
        if db_timestamp_obj.tzinfo is None:
            dt_object_local_aware = LOCAL_TIMEZONE.localize(db_timestamp_obj)
        else:
            dt_object_local_aware = db_timestamp_obj.astimezone(LOCAL_TIMEZONE)
        return dt_object_local_aware.strftime('%Y-%m-%d %H:%M:%S')
    except (ValueError, TypeError, AttributeError) as e:
        print(f"Greška pri formatiranju vremena: {e}, Original: {db_timestamp_obj}")
        return str(db_timestamp_obj)

# --- Web sučelje ---
@app.route('/')
def index():
    # Renderira početnu HTML stranicu
    return render_template('index.html')

# --- Dodavanje korisnika (radnika) ---
@app.route('/add_user', methods=['POST'])
def add_user():
    # Prima UID i ime iz forme
    uid = request.form.get('uid')
    ime = request.form.get('ime')

    if not uid or not ime:
        return jsonify({"status": "error", "message": "Nedostaju UID ili ime!"}), 400

    try:
        # Ovdje upisuje korisnika u tablicu "korisnici" (ili ažurira ako već postoji)
        g.cursor.execute(
            "INSERT INTO korisnici (uid, ime) VALUES (%s, %s) ON DUPLICATE KEY UPDATE ime = VALUES(ime)", 
            (uid, ime)
        )
        print(f"Dodano/ažurirano: Korisnik {ime} (UID: {uid})")
        return jsonify({"status": "success", "message": "Korisnik uspješno dodan/ažuriran!"}), 200
    except mysql.connector.Error as e:
        print(f"Greška pri dodavanju korisnika: {e}")
        return jsonify({"status": "error", "message": f"Greška baze podataka: {e}"}), 500

# --- Dodavanje pozicija ---
@app.route('/add_position', methods=['POST'])
def add_position():
    # Prima UID i opis pozicije iz forme
    uid = request.form.get('uid')
    opis = request.form.get('opis')

    if not uid or not opis:
        return jsonify({"status": "error", "message": "Nedostaje UID ili opis pozicije!"}), 400

    try:
        # Ovdje upisuje poziciju u tablicu "pozicije" (ili ažurira ako već postoji)
        g.cursor.execute(
            "INSERT INTO pozicije (uid, opis) VALUES (%s, %s) ON DUPLICATE KEY UPDATE opis = VALUES(opis)", 
            (uid, opis)
        )
        print(f"Dodano/ažurirano: Pozicija {opis} (UID: {uid})")
        return jsonify({"status": "success", "message": "Pozicija uspješno dodana/ažurirana!"}), 200
    except mysql.connector.Error as e:
        print(f"Greška pri dodavanju pozicije: {e}")
        return jsonify({"status": "error", "message": f"Greška baze podataka: {e}"}), 500

# --- API za RFID skeniranje (ESP32 šalje ovdje skenirane UID-ove) ---
@app.route('/scan', methods=['POST'])
def scan():
    # Prima JSON iz ESP32 (skenirani UID)
    data = request.get_json()
    scanned_uid = data.get('scanned_uid')
    
    if not scanned_uid:
        return jsonify({'error': 'Nedostaje skenirani UID!'}), 400

    try:
        # Ovdje provjerava je li skenirani UID radnik
        g.cursor.execute("SELECT ime FROM korisnici WHERE uid = %s", (scanned_uid,))
        korisnik_data = g.cursor.fetchone()

        if korisnik_data:
            # Ako je radnik -> upisuje ga u evidenciju kao prijavljenog
            korisnik_ime = korisnik_data[0]
            korisnik_uid = scanned_uid

            g.cursor.execute("UPDATE evidencija SET is_latest = 0 WHERE is_latest = 1")  # Zatvara stare zapise
            g.cursor.execute(
                "INSERT INTO evidencija (korisnik, korisnik_uid, pozicija, pozicija_uid, is_latest) VALUES (%s, %s, 'Prijavljen', %s, 1)",
                (korisnik_ime, korisnik_uid, korisnik_uid)
            )
            print(f"✔️ PRIJAVA: Radnik '{korisnik_ime}' (UID: {korisnik_uid}) je prijavljen.")
            return jsonify({
                'status': 'OK',
                'message': f'Radnik {korisnik_ime} prijavljen.',
                'user_uid': korisnik_uid,
                'type': 'user'
            }), 200

        else:
            # Ako nije radnik, provjerava je li pozicija
            g.cursor.execute("SELECT opis FROM pozicije WHERE uid = %s", (scanned_uid,))
            pozicija_data = g.cursor.fetchone()

            if pozicija_data:
                # Ako je pozicija -> veže se uz trenutno aktivnog radnika
                pozicija_opis = pozicija_data[0]
                pozicija_uid = scanned_uid

                g.cursor.execute(
                    "SELECT korisnik, korisnik_uid FROM evidencija WHERE is_latest = 1 AND pozicija = 'Prijavljen' ORDER BY vrijeme DESC LIMIT 1"
                )
                active_user_info = g.cursor.fetchone()

                if not active_user_info:
                    return jsonify({'error': 'Nema aktivnog radnika. Skenirajte prvo karticu radnika!'}), 400
                
                active_korisnik_ime = active_user_info[0]
                active_korisnik_uid = active_user_info[1]

                # Upisuje skeniranu poziciju u evidenciju
                g.cursor.execute(
                    "INSERT INTO evidencija (korisnik, korisnik_uid, pozicija, pozicija_uid, is_latest) VALUES (%s, %s, %s, %s, 1)",
                    (active_korisnik_ime, active_korisnik_uid, pozicija_opis, pozicija_uid)
                )
                print(f"SKENIRANO: Radnik '{active_korisnik_ime}' skenirao poziciju '{pozicija_opis}'")
                return jsonify({
                    'status': 'OK',
                    'message': 'Pozicija uspjesno zabiljezena.',
                    'type': 'position'
                }), 200
            else:
                # Ako nije ni radnik ni pozicija -> nepoznat tag
                print(f"Nepoznat tag skeniran: {scanned_uid}")
                return jsonify({'error': f'Nepoznat UID: {scanned_uid}. Nije ni radnik ni pozicija.'}), 404

    except mysql.connector.Error as e:
        print(f"Greška prilikom spremanja skeniranja: {e}")
        return jsonify({'status': 'error', 'message': f'Greška prilikom spremanja skeniranja: {str(e)}'}), 500

# --- API za dohvat svih skeniranja (povijest) ---
@app.route('/all_scans', methods=['GET'])
def all_scans():
    # Dohvaća sve zapise iz evidencije koji nisu zadnji (povijest kretanja)
    g.cursor.execute("SELECT korisnik, pozicija, vrijeme FROM evidencija WHERE is_latest = 0 ORDER BY vrijeme DESC")
    results = g.cursor.fetchall()

    data = []
    for r in results:
        data.append({
            'korisnik': r[0],
            'pozicija': r[1],
            'vrijeme': format_time_for_display(r[2])  # Prikazuje vrijeme u lokalnom formatu
        })
    return jsonify(data)

# --- API za dohvat trenutnog radnika i pozicija ---
@app.route('/current_scans', methods=['GET'])
def current_scans():
    # Dohvaća trenutne skenove (zadnje stanje)
    g.cursor.execute("SELECT korisnik, pozicija, vrijeme FROM evidencija WHERE is_latest = 1 AND pozicija != 'Prijavljen' ORDER BY vrijeme ASC")
    results = g.cursor.fetchall()

    g.cursor.execute("SELECT korisnik, vrijeme FROM evidencija WHERE is_latest = 1 AND pozicija = 'Prijavljen' ORDER BY vrijeme ASC LIMIT 1")
    active_user_login = g.cursor.fetchone()

    data = []
    if active_user_login:
        # Dodaje radnika koji je trenutno prijavljen
        data.append({
            'korisnik': active_user_login[0],
            'pozicija': 'Prijavljen',
            'vrijeme': format_time_for_display(active_user_login[1]),
            'is_login': True
        })

    for r in results:
        # Dodaje sve pozicije na kojima je trenutno aktivni radnik
        data.append({
            'korisnik': r[0],
            'pozicija': r[1],
            'vrijeme': format_time_for_display(r[2]),
            'is_login': False
        })
    return jsonify(data)

# --- Pokretanje Flask servera ---
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
