import requests
import json
import os
from dotenv import load_dotenv
import streamlit as st
import re

load_dotenv()

def generate_questions(subjects):
    # 1. Use your API Key
    API_KEY = os.getenv("GEMINI_API_KEY") or "AIzaSyB_8a4qV1BB2YZJ6xV-q6de6z1JmDFhLQg"
    
    # 2. Systematic URL: Using v1 (Stable) and gemini-2.0-flash
    # If 2.0 fails in your region, change 'gemini-2.0-flash' to 'gemini-1.5-flash'
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={API_KEY}"
    
    # 3. Structured Prompt for exact JSON output
    prompt = f"""
    Generate 5 multiple-choice questions on: {", ".join(subjects)}.
    Return ONLY a JSON array. No markdown, no conversational text.
    Format:
    [
      {{"id": 1, "question": "text", "options": ["A", "B", "C", "D"], "answer": "A"}}
    ]
    """

    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    
    try:
        # 4. Make the request
        response = requests.post(url, json=payload, timeout=15)
        
        if response.status_code != 200:
            st.error(f"API Error {response.status_code}: {response.text}")
            return []

        data = response.json()
        
        # 5. Extract and Clean JSON
        raw_text = data['candidates'][0]['content']['parts'][0]['text']
        
        # This regex removes any possible ```json ... ``` blocks the AI might add
        json_content = re.search(r'\[.*\]', raw_text, re.DOTALL)
        if json_content:
            return json.loads(json_content.group(0))
        else:
            return json.loads(raw_text)

    except Exception as e:
        st.error(f"System Exception: {str(e)}")
        return []