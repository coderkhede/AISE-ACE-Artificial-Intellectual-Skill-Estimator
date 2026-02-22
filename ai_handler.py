import requests
import json
import os
from dotenv import load_dotenv
import streamlit as st
import re

load_dotenv()

def generate_questions(subjects):
    # 1. Use your API Key
    API_KEY = os.getenv("GEMINI_API_KEY") or "AIzaSyBmMvxSsdYN__nIo9UpJMiMjSmgnAsPKLc"
    
    # 2. Systematic URL: Using v1 (Stable) and gemini-2.0-flash
    # If 2.0 fails in your region, change 'gemini-2.0-flash' to 'gemini-1.5-flash'
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"
    
    # 3. Structured Prompt for exact JSON output
    prompt = f"""
    You are an expert academic examiner. Your task is to generate a comprehensive assessment.

    SUBJECTS TO COVER: {", ".join(subjects)}

    STRICT REQUIREMENTS:
    1. For EVERY specific topic within the subjects above, generate EXACTLY 5 high-quality Multiple Choice Questions.
    2. If multiple subjects are provided, distribute the questions evenly.
    3. Total questions must be at least {len(subjects) * 5}.
    4. Each question must have exactly 4 options (A, B, C, D).
    5. Ensure questions vary in difficulty (Basic, Intermediate, Advanced).

    OUTPUT FORMAT:
    Return ONLY a valid JSON array of objects. Do not include markdown formatting like ```json.
    The structure must be:
    [
    {{
        "id": 1,
        "topic": "Topic Name",
        "question": "The question text?",
        "options": ["Option A", "Option B", "Option C", "Option D"] with thier ids,
        "answer": correct option id (0, 1, 2, or 3),
        "difficulty": "Intermediate"
    }}
    ]

    Begin generating the JSON array now:
    """

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "maxOutputTokens": 8192, # Raised to 8192 for 50+ questions
            "temperature": 0.2,      # Lowered for higher accuracy in answer indices
            "response_mime_type": "application/json" 
        }
    }
    
    try:
        # 4. Make the request
        response = requests.post(url, json=payload, timeout=120)
        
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
    
def analyze_performance(report_data):
    API_KEY = os.getenv("GEMINI_API_KEY")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={API_KEY}"
    
    prompt = f"""
    Analyze the following student test report.
    Report: {report_data}
    
    Return ONLY a valid JSON object. No markdown.
    {{
      "strengths": ["topic1", "topic2"],
      "weaknesses": ["topic1", "topic2"],
      "advice": "one short sentence"
    }}
    """
    
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "response_mime_type": "application/json"
        }
    }
    
    try:
        # (connect_timeout, read_timeout)
        # 5 seconds to connect, 240 seconds to wait for the full JSON
        response = requests.post(url, json=payload, timeout=(5, 240)) 
        
        if response.status_code == 200:
            return response.json()['candidates'][0]['content']['parts'][0]['text']
        else:
            print(f"API Error: {response.status_code}")
            return None
    except requests.exceptions.ReadTimeout:
        return '{"strengths": ["Analysis Timed Out"], "weaknesses": ["Analysis Timed Out"], "advice": "Please refresh the dashboard."}'
    except Exception as e:
        return None