import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",       # Replace this
        password="Goodluck123#",   # Replace this
        database="portfolio_manager"
    )
