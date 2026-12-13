import psycopg2

try:
    c = psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="1234",
        host="localhost",
        port="5432",
    )
except UnicodeDecodeError as e:
    print("REAL ERROR:", e.object.decode("cp1251", errors="replace"))
    raise SystemExit(1)

c.autocommit = True
cur = c.cursor()

cur.execute("SELECT 1 FROM pg_roles WHERE rolname='postg_user'")
if not cur.fetchone():
    cur.execute("CREATE USER postg_user WITH PASSWORD '1234'")
    print("USER CREATED")
else:
    cur.execute("ALTER USER postg_user WITH PASSWORD '1234'")
    print("USER EXISTS, PASSWORD RESET")

cur.execute("SELECT 1 FROM pg_database WHERE datname='edu_sky_db'")
if not cur.fetchone():
    cur.execute("CREATE DATABASE edu_sky_db OWNER postg_user")
    print("DATABASE CREATED")
else:
    print("DATABASE EXISTS")

cur.execute("GRANT ALL PRIVILEGES ON DATABASE edu_sky_db TO postg_user")
print("GRANT OK")
