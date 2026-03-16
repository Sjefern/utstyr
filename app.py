from flask import Flask, render_template, request, redirect
import mysql.connector

# Importerer dato- og tidsfunksjoner
from datetime import datetime, timedelta
from config import DB_CONFIG

# Oppretter Flask‑applikasjonen
app = Flask(__name__)

# Funksjon som lager en ny databasekobling hver gang den kalles
def get_db():
    return mysql.connector.connect(**DB_CONFIG)


#hoved side
@app.route("/")  # Definerer URL-ruten for forsiden
def index():
    return render_template("index.html")  # Viser index.html


# utstyrs liste
@app.route("/utstyr")  # Rute for å vise alt utstyr
def utstyr():
    conn = get_db()  # Åpner databasekobling
    cursor = conn.cursor(dictionary=True)  # Lager cursor som returnerer dict
    cursor.execute("SELECT * FROM utstyr")  # Henter alt utstyr
    utstyr_liste = cursor.fetchall()  # Lagrer resultatet i en liste
    conn.close()  # Lukker koblingen
    return render_template("utstyr.html", utstyr=utstyr_liste)  # Sender data til HTML


# låne utstyr
@app.route("/lan", methods=["GET", "POST"])  # Rute for å låne utstyr
def lan_utstyr():
    conn = get_db()  # Åpner databasekobling
    cursor = conn.cursor(dictionary=True)  # Lager cursor

    if request.method == "POST":  # Hvis brukeren sender inn skjemaet
        utstyr_id = request.form["utstyr_id"]  # Henter valgt utstyr
        navn_laner = request.form["navn_laner"]  # Henter navn på låner
        dager = int(request.form["dager"])  # Hvor lenge utstyret skal lånes

        dato_lant = datetime.now()  # Dagens dato
        dato_levering = dato_lant + timedelta(days=dager)  # Beregner leveringsdato

        # Setter utstyret som utilgjengelig
        cursor.execute(
            "UPDATE utstyr SET tilgjengelig = FALSE WHERE id = %s",
            (utstyr_id,)
        )

        # Registrerer lånet i databasen
        cursor.execute("""
            INSERT INTO lan (utstyr_id, navn_laner, dato_lant, dato_levering)
            VALUES (%s, %s, %s, %s)
        """, (utstyr_id, navn_laner, dato_lant, dato_levering))

        conn.commit()  # Lagrer endringer i databasen
        conn.close()  # Lukker koblingen
        return redirect("/lane_liste")  # Sender brukeren til lånelisten

    # Hvis GET: hent kun utstyr som er tilgjengelig
    cursor.execute("SELECT * FROM utstyr WHERE tilgjengelig = TRUE")
    tilgjengelig = cursor.fetchall()  # Henter alle tilgjengelige enheter
    conn.close()  # Lukker koblingen

    return render_template("lan_utstyr.html", utstyr=tilgjengelig)  # Viser skjemaet



# låneliste
@app.route("/lane_liste")  # Rute for å vise alle lån
def lane_liste():
    conn = get_db()  # Åpner databasekobling
    cursor = conn.cursor(dictionary=True)  # Lager cursor

    # Henter alle lån og kobler dem med utstyrstabellen
    cursor.execute("""
        SELECT lan.id, utstyr.navn, lan.navn_laner,
               lan.dato_lant, lan.dato_levering
        FROM lan
        JOIN utstyr ON lan.utstyr_id = utstyr.id
    """)

    lan_liste = cursor.fetchall()  # Henter resultatet
    conn.close()  # Lukker koblingen
    return render_template("lane_liste.html", lan=lan_liste)  # Sender data til HTML


# Starter Flask‑serveren hvis filen kjøres direkte
if __name__ == "__main__":
    app.run()
