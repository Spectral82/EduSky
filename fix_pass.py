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
c.cursor().execute("ALTER USER postg_user WITH PASSWORD '1234'")
print("PASSWORD RESET OK")
