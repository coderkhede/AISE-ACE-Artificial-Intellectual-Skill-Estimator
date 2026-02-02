import mysql.connector
from mysql.connector import Error
import streamlit as st

def get_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',      # Your MySQL username
            password='Mysqlpass2774@', # Your MySQL password
            database='ai_skill_db'
        )
        return connection
    except Error as e:
        st.error(f"Error connecting to MySQL: {e}")
        return None

def add_user(full_name, email, username, password):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        try:
            query = "INSERT INTO users (full_name, email, username, password) VALUES (%s, %s, %s, %s)"
            cursor.execute(query, (full_name, email, username, password))
            conn.commit()
            return True
        except Error as e:
            st.error(f"User registration failed: {e}")
            return False
        finally:
            conn.close()

def check_user(username, password):
    conn = get_connection()
    if conn:
        cursor = conn.cursor()
        query = "SELECT * FROM users WHERE username = %s AND password = %s"
        cursor.execute(query, (username, password))
        user = cursor.fetchone()
        conn.close()
        return user
    return None