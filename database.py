import mysql.connector
from mysql.connector import Error
import streamlit as st
import hashlib  # <--- ADD THIS
import uuid     # <--- ADD THIS (for test_session_id)
import json     # <--- ADD THIS (if not already there)

# ... your get_connection and check_user functions ...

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

def check_user(username, password):
    conn = get_connection()
    if conn:
        try:
            # Using dictionary=False (default) so it returns a tuple like (1, 'user', 'pass')
            # This matches the st.session_state.user_id = user_data[0] logic in login.py
            cursor = conn.cursor()
            
            query = "SELECT * FROM users WHERE username = %s AND password = %s"
            cursor.execute(query, (username, password))
            
            user_data = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            return user_data # Returns the tuple or None if not found
        except Error as e:
            st.error(f"Database error: {e}")
            return None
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



def log_test_and_prune(user_id, subject, questions, user_answers):
    conn = get_connection()
    cursor = conn.cursor()
    test_session_id = str(uuid.uuid4())
    
    for i, q in enumerate(questions):
        user_ans = user_answers.get(i)
        correct_idx = int(q['answer'])
        correct_ans = q['options'][correct_idx]
        
        # KEYWORD MATCH: Using 'is_correct' everywhere
        is_correct = 1 if str(user_ans).strip() == str(correct_ans).strip() else 0
        q_hash = hashlib.sha256(q['question'].encode()).hexdigest()
        
        query = """
        INSERT INTO question_history (user_id, test_session_id, subject, question_text_hash, is_correct)
        VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (user_id, test_session_id, subject, q_hash, is_correct))

    # PRUNING LOGIC
    cursor.execute("""
        SELECT test_session_id 
        FROM question_history 
        WHERE user_id = %s AND subject = %s 
        GROUP BY test_session_id 
        ORDER BY MAX(test_date) DESC
    """, (user_id, subject))
    
    sessions = cursor.fetchall() # Returns list of tuples like [('id1',), ('id2',)]
    
    if len(sessions) > 5:
        # Get the IDs of sessions beyond the most recent 5
        sessions_to_delete = [s[0] for s in sessions[5:]]
        
        for old_id in sessions_to_delete:
            cursor.execute("DELETE FROM question_history WHERE test_session_id = %s", (old_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    return test_session_id # Returning this so assessment.py can link the analysis

def save_analysis_to_db(user_id, test_session_id, analysis_json):
    conn = get_connection()
    cursor = conn.cursor()
    # KEYWORD MATCH: Keys must match columns in your 'analysis_history' table
    query = """
    INSERT INTO analysis_history (user_id, test_session_id, strengths, weaknesses, advice)
    VALUES (%s, %s, %s, %s, %s)
    """
    cursor.execute(query, (
        user_id, 
        test_session_id, 
        json.dumps(analysis_json.get('strengths', [])), 
        json.dumps(analysis_json.get('weaknesses', [])), 
        analysis_json.get('advice', '')
    ))
    conn.commit()
    cursor.close()
    conn.close()

def get_latest_analysis(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = "SELECT strengths, weaknesses, advice FROM analysis_history WHERE user_id = %s ORDER BY created_at DESC LIMIT 1"
    cursor.execute(query, (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result