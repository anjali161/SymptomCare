

import streamlit as st
import requests

SUPABASE_URL = st.secrets["SUPABASE_URL"].rstrip("/")
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]


def signup(email, password, full_name):
    return requests.post(
        f"{SUPABASE_URL}/auth/v1/signup",
        headers={"apikey": SUPABASE_KEY},
        json={
            "email": email,
            "password": password,
            "data": {
                "full_name": full_name
            }
        },
        timeout=20
    )


def login(email, password):
    return requests.post(
        f"{SUPABASE_URL}/auth/v1/token?grant_type=password",
        headers={"apikey": SUPABASE_KEY},
        json={"email": email, "password": password},
        timeout=20
    )


def logout(access_token):
    return requests.post(
        f"{SUPABASE_URL}/auth/v1/logout",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}"
        },
        timeout=20
    )
def save_prediction(access_token, user_id, symptoms, disease, model_name):
    return requests.post(
        f"{SUPABASE_URL}/rest/v1/prediction_history",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        },
        json={
            "user_id": user_id,
            "symptoms": symptoms,
            "predicted_disease": disease,
            "model_name": model_name
        },
        timeout=20
    )

def save_chat_message(access_token, user_id, conversation_id, role, content):
    return requests.post(
        f"{SUPABASE_URL}/rest/v1/chat_history",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        },
        json={
            "user_id": user_id,
            "conversation_id": conversation_id,
            "role": role,
            "content": content
        },
        timeout=20
    )
def get_prediction_history(access_token, user_id):
    return requests.get(
        f"{SUPABASE_URL}/rest/v1/prediction_history",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}"
        },
        params={
            "select": "*",
            "user_id": f"eq.{user_id}",
            "order": "created_at.desc"
        },
        timeout=20
    )

def get_profile(access_token, user_id):
    return requests.get(
        f"{SUPABASE_URL}/rest/v1/profiles",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}"
        },
        params={
            "select": "*",
            "id": f"eq.{user_id}"
        },
        timeout=20
    )


def save_profile(access_token, user_id, profile_data):
    return requests.patch(
        f"{SUPABASE_URL}/rest/v1/profiles",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        },
        params={
            "id": f"eq.{user_id}"
        },
        json=profile_data,
        timeout=20
    )
def get_chat_history(access_token, user_id, conversation_id):
    return requests.get(
        f"{SUPABASE_URL}/rest/v1/chat_history",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}"
        },
        params={
            "select": "*",
            "user_id": f"eq.{user_id}",
            "conversation_id": f"eq.{conversation_id}",
            "order": "created_at.asc"
        },
        timeout=20
    )
def get_chat_conversations(access_token, user_id):
    return requests.get(
        f"{SUPABASE_URL}/rest/v1/chat_history",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {access_token}"
        },
        params={
            "select": "conversation_id,created_at,content,role",
            "user_id": f"eq.{user_id}",
            "order": "created_at.desc"
        },
        timeout=20
    )
