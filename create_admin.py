from db_connection import get_db_connection
from werkzeug.security import generate_password_hash
from getpass import getpass

username = input("Enter Admin Username: ")
email = input("Enter Admin Email: ")
password = getpass("Enter Admin Password: ")

hashed_password = generate_password_hash(password)

connection = get_db_connection()

if connection:
    try:
        cursor = connection.cursor()

        query = """
        INSERT INTO admins (username, email, password)
        VALUES (%s, %s, %s)
        """

        values = (username, email, hashed_password)

        cursor.execute(query, values)
        connection.commit()

        print("Admin Account Created Successfully!")

    except Exception as e:
        print("Error:", e)

    finally:
        cursor.close()
        connection.close()
else:
    print("Database Connection Failed!")