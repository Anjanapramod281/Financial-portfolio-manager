from db_config import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT username, email FROM users")

print("Users in the system:")
for row in cursor.fetchall():
    print(row)

conn.close()
