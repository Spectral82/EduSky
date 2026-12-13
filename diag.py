import psycopg2

try:
    psycopg2.connect(
        dbname="edu_sky_db",
        user="postg_user",
        password="1234",
        host="localhost",
        port="5432",
    )
    print("CONNECT OK")
except UnicodeDecodeError as e:
    print("REAL ERROR:", e.object.decode("cp1251", errors="replace"))
except Exception as e:
    print("ERROR:", type(e).__name__, e)
