import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

zones = {

    # ================= NORTH =================

    "Abadam": "North",
    "Dikwa": "North",
    "Gubio": "North",
    "Guzamala": "North",
    "Kukawa": "North",
    "Magumeri": "North",
    "Marte": "North",
    "Mobbar": "North",
    "Monguno": "North",
    "Ngala": "North",
    "Nganzai": "North",

    # ================= CENTRAL =================

    "Bama": "Central",
    "Chibok": "Central",
    "Damboa": "Central",
    "Gwoza": "Central",
    "Jere": "Central",
    "Kaga": "Central",
    "Kala-Balge": "Central",
    "Konduga": "Central",
    "Mafa": "Central",
    "Maiduguri": "Central",

    # ================= SOUTH =================

    "Askira-Uba": "South",
    "Bayo": "South",
    "Biu": "South",
    "Hawul": "South",
    "Kwaya Kusar": "South",
    "Shani": "South"

}

updated = 0

for lgea, zone in zones.items():

    cursor.execute("""

        UPDATE lgeas

        SET senatorial_zone=?

        WHERE lgea_name=?

    """, (zone, lgea))

    updated += cursor.rowcount

conn.commit()
conn.close()

print(f"{updated} LGEAs updated successfully.")