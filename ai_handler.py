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
    


def analyze_performance(report_json_string):
    """
    Sends the full test report to Gemini and returns a structured 
    analysis of strengths and weaknesses.
    """
    API_KEY = os.getenv("GEMINI_API_KEY") or "AIzaSyBmMvxSsdYN__nIo9UpJMiMjSmgnAsPKLc"
    # Using 2.5 Flash Lite for high speed and reliable JSON output
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={API_KEY}"
    
    prompt = f"""
    Analyze this report: {report_json_string}
    Return ONLY a JSON object with these EXACT keys: "strengths", "weaknesses", "advice".
    
    
    {report_json_string}
    
    Tasks:
    1. Identify specific technical strengths based on correct answers.
    2. Identify specific technical weaknesses based on incorrect answers or patterns.
    3. Provide one concise, encouraging piece of advice for improvement.

    IMPORTANT: Return ONLY a valid JSON object with the following keys:
    {{
      "strengths": ["list of specific topics"],
      "weaknesses": ["list of specific topics"],
      "advice": "your advice string"
    }}
    """
    
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "response_mime_type": "application/json",
            "temperature": 0.2  # Low temperature for more factual, consistent analysis
        }
    }
    
    try:
        # Long timeout for detailed analysis
        response = requests.post(url, json=payload, timeout=(5, 60))
        
        if response.status_code == 200:
            content = response.json()['candidates'][0]['content']['parts'][0]['text']
            
            # Clean the output (removes markdown code blocks if present)
            clean_content = content.replace("```json", "").replace("```", "").strip()
            return clean_content
        else:
            print(f"AI Analysis Error: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"Request failed: {e}")
        return None