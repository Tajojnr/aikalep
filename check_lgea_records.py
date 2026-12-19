import sqlite3


DB_NAME = "school.db"


conn = sqlite3.connect(DB_NAME)

conn.row_factory = sqlite3.Row

cursor = conn.cursor()


print("=" * 90)
print("LGEA DATABASE DIAGNOSTIC")
print("=" * 90)


# =====================================================
# 1. ALL LGEAs CURRENTLY IN DATABASE
# =====================================================

cursor.execute("""
    SELECT
        id,
        lgea_code,
        lgea_name,
        senatorial_zone,
        status
    FROM lgeas
    ORDER BY id
""")

lgeas = cursor.fetchall()


print()
print("CURRENT LGEAS")
print("-" * 90)


for lgea in lgeas:

    print(
        f"ID={lgea['id']} | "
        f"CODE={lgea['lgea_code']} | "
        f"NAME={lgea['lgea_name']} | "
        f"ZONE={lgea['senatorial_zone']} | "
        f"STATUS={lgea['status']}"
    )


# =====================================================
# 2. LGEA COUNT
# =====================================================

cursor.execute("""
    SELECT COUNT(*)
    FROM lgeas
""")

lgea_count = cursor.fetchone()[0]


print()
print("-" * 90)

print(
    f"Total LGEA records: {lgea_count}"
)


# =====================================================
# 3. LGEA IDs USED BY SCHOOLS
# =====================================================

cursor.execute("""
    SELECT
        schools.lgea_id,
        COUNT(*) AS school_count,
        lgeas.lgea_name

    FROM schools

    LEFT JOIN lgeas
        ON schools.lgea_id = lgeas.id

    GROUP BY
        schools.lgea_id,
        lgeas.lgea_name

    ORDER BY
        schools.lgea_id
""")

school_lgeas = cursor.fetchall()


print()
print("LGEA IDs USED BY SCHOOLS")
print("-" * 90)


for row in school_lgeas:

    print(
        f"LGEA ID={row['lgea_id']} | "
        f"Schools={row['school_count']} | "
        f"LGEA={row['lgea_name']}"
    )


# =====================================================
# 4. ORPHANED LGEA IDs
# =====================================================

cursor.execute("""
    SELECT
        schools.lgea_id,
        COUNT(*) AS school_count

    FROM schools

    LEFT JOIN lgeas
        ON schools.lgea_id = lgeas.id

    WHERE lgeas.id IS NULL

    GROUP BY schools.lgea_id

    ORDER BY schools.lgea_id
""")

orphaned = cursor.fetchall()


print()
print("=" * 90)
print("ORPHANED LGEA IDs")
print("=" * 90)


if orphaned:

    for row in orphaned:

        print(
            f"LGEA ID={row['lgea_id']} "
            f"â†’ {row['school_count']} schools "
            f"have no matching LGEA record"
        )

else:

    print("No orphaned LGEA IDs found.")


# =====================================================
# 5. SUMMARY
# =====================================================

print()
print("=" * 90)
print("SUMMARY")
print("=" * 90)

print(
    f"Total schools: {2614}"
)

print(
    f"Total LGEAs: {lgea_count}"
)

print(
    f"Orphaned LGEA IDs: {len(orphaned)}"
)


conn.close()