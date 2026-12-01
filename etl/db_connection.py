# Connect to MySQL
import mysql.connector
from getpass import getpass


def connect_to_database():
    """
    Establish a connection to the Team 3 MySQL database.
    This function can be reused by the importer and exporter.
    This will be a fundamental part of the program, to be a reuseable component. 
    """

    username = input("MySQL user [root]: ").strip()

    if username == "":
        username = "root"

    password = getpass("MySQL password: ")

    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user=username,
        password=password,
        database="cs430_team3"
    )

    print("Successfully connected to cs430_team3.")

    return connection


# Test the connection when this file is run directly.
if __name__ == "__main__":

    connection = connect_to_database()

    cursor = connection.cursor()

    cursor.execute("SHOW TABLES")

    for table in cursor.fetchall():
        print(table[0])

    cursor.close()
    connection.close()
