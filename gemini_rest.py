
import streamlit as st
import requests

GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

def get_gemini_response(messages):

    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"

    contents = []

    for message in messages:
        role = "model" if message["role"] == "assistant" else "user"

        contents.append({
            "role": role,
            "parts": [{"text": message["content"]}]
        })

    response = requests.post(
        url,
        headers={
            "x-goog-api-key": GEMINI_API_KEY,
            "Content-Type": "application/json"
        },
        json={
            "systemInstruction": {
                "parts": [{
                    "text": (
                        "You are SymptomCare's health information assistant. "
                        "Give clear, empathetic, evidence-informed general "
                        "health information. Never claim to diagnose diseases "
                        "or prescribe treatment. Encourage users to consult "
                        "qualified healthcare professionals. For emergencies, "
                        "advise immediate medical attention."
                    )
                }]
            },
            "contents": contents,
            "generationConfig": {
            
                "maxOutputTokens": 1200
            }
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    return data["candidates"][0]["content"]["parts"][0]["text"]
