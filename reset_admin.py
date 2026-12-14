from db_connection import get_db_connection
from werkzeug.security import generate_password_hash

new_password = input("Enter New Admin Password: ")

hashed_password = generate_password_hash(new_password)

connection = get_db_connection()

if connection:
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE admins SET password = %s WHERE username = %s",
        (hashed_password, "admin")
    )

    connection.commit()

    if cursor.rowcount > 0:
        print("Admin Password Updated Successfully!")
    else:
        print("Admin Username Not Found!")

    cursor.close()
    connection.close()