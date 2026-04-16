#!/usr/bin/env python3
"""
FinFlow - Sistema de Business Intelligence Financiero
Sistema de gestión financiera personal con análisis avanzado
"""

import json
import hashlib
import csv
import io
from pathlib import Path
from datetime import datetime, date, timedelta
import re

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

from bi_avanzado import BIAvanzado
st.set_page_config(
    page_title="FinFlow Objetivo",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS para sidebar
st.markdown(
    """
    <style>
        /* Asegurar que el botón del sidebar siempre esté visible */
        button[data-testid="baseButton-header"] {
            display: block !important;
            visibility: visible !important;
        }
        
        /* Forzar sidebar visible si está oculto */
        [data-testid="stSidebar"][aria-expanded="false"] {
            display: block !important;
            visibility: visible !important;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Estilos CSS
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    :root {
        --bbva-blue-strong: #001F3F;
        --bbva-blue: #003366;
        --bbva-light-blue: #004481;
        --bbva-accent: #0066CC;
        --bbva-gradient-start: #001F3F;
        --bbva-gradient-mid: #003366;
        --bbva-gradient-end: #004481;
        --glass-bg: rgba(255, 255, 255, 0.08);
        --glass-border: rgba(255, 255, 255, 0.18);
        --glass-bg-strong: rgba(255, 255, 255, 0.12);
        --text-primary: #ffffff;
        --text-secondary: rgba(255, 255, 255, 0.85);
        --success: #00C853;
        --warning: #FF9800;
        --danger: #E53935;
    }

    * {
        font-family: 'Inter', sans-serif;
    }

    body {
        background: linear-gradient(135deg, var(--bbva-gradient-start) 0%, var(--bbva-gradient-mid) 50%, var(--bbva-gradient-end) 100%);
        background-size: 400% 400%;
        animation: gradientShift 20s ease infinite;
        min-height: 100vh;
        margin: 0;
        padding: 0;
        position: relative;
        overflow-x: hidden;
    }

    /* Burbujas de jabón animadas */
    .bubbles-container {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 1;
        overflow: hidden;
    }

    .bubble {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.1);
        border: 2px solid rgba(255, 255, 255, 0.3);
        box-shadow: 
            inset 0 0 20px rgba(255, 255, 255, 0.2),
            inset -30px -30px 40px rgba(255, 255, 255, 0.15),
            inset 30px 30px 40px rgba(0, 0, 0, 0.1),
            0 0 20px rgba(255, 255, 255, 0.1),
            inset 0 0 60px rgba(255, 255, 255, 0.05);
        animation: float linear infinite;
        opacity: 0.6;
    }

    .bubble::before {
        content: '';
        position: absolute;
        top: 15%;
        left: 20%;
        width: 25%;
        height: 25%;
        background: rgba(255, 255, 255, 0.4);
        border-radius: 50%;
        filter: blur(8px);
    }

    .bubble::after {
        content: '';
        position: absolute;
        top: 25%;
        left: 15%;
        width: 15%;
        height: 15%;
        background: rgba(255, 255, 255, 0.3);
        border-radius: 50%;
        filter: blur(5px);
    }

    @keyframes float {
        0% {
            transform: translateY(100vh) translateX(0) scale(0);
            opacity: 0;
        }
        10% {
            opacity: 0.6;
        }
        90% {
            opacity: 0.6;
        }
        100% {
            transform: translateY(-100px) translateX(100px) scale(1);
            opacity: 0;
        }
    }

    /* Generar múltiples burbujas con diferentes tamaños y velocidades */
    .bubble:nth-child(1) { width: 60px; height: 60px; left: 10%; animation-duration: 15s; animation-delay: 0s; }
    .bubble:nth-child(2) { width: 80px; height: 80px; left: 20%; animation-duration: 18s; animation-delay: 2s; }
    .bubble:nth-child(3) { width: 50px; height: 50px; left: 30%; animation-duration: 12s; animation-delay: 4s; }
    .bubble:nth-child(4) { width: 90px; height: 90px; left: 40%; animation-duration: 20s; animation-delay: 1s; }
    .bubble:nth-child(5) { width: 70px; height: 70px; left: 50%; animation-duration: 16s; animation-delay: 3s; }
    .bubble:nth-child(6) { width: 55px; height: 55px; left: 60%; animation-duration: 14s; animation-delay: 5s; }
    .bubble:nth-child(7) { width: 85px; height: 85px; left: 70%; animation-duration: 19s; animation-delay: 2.5s; }
    .bubble:nth-child(8) { width: 65px; height: 65px; left: 80%; animation-duration: 17s; animation-delay: 4.5s; }
    .bubble:nth-child(9) { width: 75px; height: 75px; left: 90%; animation-duration: 21s; animation-delay: 1.5s; }
    .bubble:nth-child(10) { width: 45px; height: 45px; left: 15%; animation-duration: 13s; animation-delay: 6s; }
    .bubble:nth-child(11) { width: 95px; height: 95px; left: 25%; animation-duration: 22s; animation-delay: 3.5s; }
    .bubble:nth-child(12) { width: 58px; height: 58px; left: 35%; animation-duration: 15.5s; animation-delay: 7s; }

    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 0.5; }
        50% { transform: scale(1.1); opacity: 0.8; }
    }

    .stApp {
        background: transparent !important;
    }

    /* Glassmorphism Container - Estilo Apple */
    .glass-container {
        background: var(--glass-bg-strong);
        backdrop-filter: blur(40px) saturate(200%);
        -webkit-backdrop-filter: blur(40px) saturate(200%);
        border: 1px solid var(--glass-border);
        border-radius: 28px;
        padding: 2rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37),
                    inset 0 1px 0 0 rgba(255, 255, 255, 0.2);
        margin: 1rem 0;
    }

    .glass-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(30px) saturate(180%);
        -webkit-backdrop-filter: blur(30px) saturate(180%);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 24px;
        padding: 1.5rem;
        box-shadow: 0 6px 24px 0 rgba(0, 0, 0, 0.25),
                    inset 0 1px 0 0 rgba(255, 255, 255, 0.15);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .glass-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 32px 0 rgba(0, 0, 0, 0.4),
                    inset 0 1px 0 0 rgba(255, 255, 255, 0.2);
    }

    /* Login Styles - Ultra Compacto y Elegante */
    .login-wrapper {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 100vh;
        padding: 1rem;
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
    }

    .login-container {
        max-width: 300px;
        width: 100%;
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(80px) saturate(200%);
        -webkit-backdrop-filter: blur(80px) saturate(200%);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 24px;
        padding: 1.5rem 1.3rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5),
                    inset 0 1px 1px rgba(255, 255, 255, 0.3),
                    inset 0 -1px 1px rgba(255, 255, 255, 0.1),
                    0 0 0 1px rgba(255, 255, 255, 0.1);
        position: relative;
        overflow: hidden;
        z-index: 10;
    }

    .login-container::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle at 30% 30%, rgba(255, 255, 255, 0.15) 0%, transparent 50%),
                    radial-gradient(circle at 70% 70%, rgba(255, 255, 255, 0.1) 0%, transparent 50%);
        pointer-events: none;
        opacity: 0.8;
        animation: liquidShift 8s ease-in-out infinite;
    }

    .login-container::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(135deg, 
                    rgba(255, 255, 255, 0.1) 0%, 
                    transparent 25%,
                    transparent 75%,
                    rgba(255, 255, 255, 0.05) 100%);
        pointer-events: none;
        border-radius: 24px;
    }

    @keyframes liquidShift {
        0%, 100% { transform: translate(0, 0) scale(1); }
        50% { transform: translate(10px, 10px) scale(1.05); }
    }

    /* Logo arriba */
    .app-logo {
        position: fixed;
        top: 1.5rem;
        left: 50%;
        transform: translateX(-50%);
        color: rgba(255, 255, 255, 0.9);
        font-size: 1.1rem;
        font-weight: 600;
        letter-spacing: 2px;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
        z-index: 100;
        font-family: 'Inter', sans-serif;
    }

    /* Button Styles - Liquid Glass */
    .stButton > button {
        width: 100%;
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(25px) saturate(180%);
        -webkit-backdrop-filter: blur(25px) saturate(180%);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.25);
        border-radius: 12px;
        padding: 0.65rem 1rem;
        font-weight: 500;
        font-size: 0.85rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2),
                    inset 0 1px 1px rgba(255, 255, 255, 0.2),
                    inset 0 -1px 1px rgba(255, 255, 255, 0.1),
                    0 0 0 0.5px rgba(255, 255, 255, 0.05);
        letter-spacing: 0.1px;
        margin-top: 0.3rem;
        position: relative;
        overflow: hidden;
    }

    .stButton > button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transition: left 0.5s;
    }

    .stButton > button:hover::before {
        left: 100%;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        background: rgba(255, 255, 255, 0.12);
        border-color: rgba(255, 255, 255, 0.35);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3),
                    inset 0 1px 2px rgba(255, 255, 255, 0.3),
                    inset 0 -1px 1px rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(30px) saturate(200%);
        -webkit-backdrop-filter: blur(30px) saturate(200%);
    }

    .stButton > button:active {
        transform: translateY(0);
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.2),
                    inset 0 1px 1px rgba(255, 255, 255, 0.15);
    }

    /* Input Styles - Liquid Glass */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select {
        background: rgba(255, 255, 255, 0.06) !important;
        backdrop-filter: blur(20px) saturate(180%);
        -webkit-backdrop-filter: blur(20px) saturate(180%);
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 10px !important;
        padding: 0.55rem 0.85rem !important;
        font-size: 0.85rem !important;
        color: white !important;
        transition: all 0.2s ease !important;
        box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.1),
                    inset 0 -1px 1px rgba(255, 255, 255, 0.1),
                    0 0 0 0.5px rgba(255, 255, 255, 0.05) !important;
        position: relative;
    }

    .stTextInput > div > div > input::placeholder,
    .stNumberInput > div > div > input::placeholder {
        color: rgba(255, 255, 255, 0.45) !important;
        font-size: 0.85rem !important;
    }

    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus {
        background: rgba(255, 255, 255, 0.1) !important;
        border-color: rgba(255, 255, 255, 0.35) !important;
        box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.12),
                    inset 0 1px 3px rgba(0, 0, 0, 0.1),
                    inset 0 -1px 1px rgba(255, 255, 255, 0.15) !important;
        outline: none !important;
        backdrop-filter: blur(25px) saturate(200%) !important;
        -webkit-backdrop-filter: blur(25px) saturate(200%) !important;
    }

    /* Label Styles - Más Compacto */
    .stTextInput label,
    .stNumberInput label,
    .stSelectbox label {
        color: rgba(255, 255, 255, 0.85) !important;
        font-weight: 400 !important;
        font-size: 0.8rem !important;
        margin-bottom: 0.3rem !important;
    }

    /* Step Indicator */
    .step-indicator {
        display: flex;
        justify-content: center;
        gap: 1rem;
        margin: 2rem 0;
        flex-wrap: wrap;
    }

    .step {
        width: 50px;
        height: 50px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1.2rem;
        background: rgba(255, 255, 255, 0.2);
        border: 2px solid rgba(255, 255, 255, 0.4);
        color: white;
        transition: all 0.3s ease;
    }

    .step.active {
        background: var(--bbva-light-blue);
        border-color: white;
        box-shadow: 0 0 20px rgba(0, 115, 230, 0.6);
        transform: scale(1.1);
    }

    .step.completed {
        background: var(--success);
        border-color: white;
    }

    /* Alert Boxes */
    .alert-success {
        background: rgba(0, 200, 83, 0.2);
        border: 1px solid rgba(0, 200, 83, 0.5);
        border-radius: 12px;
        padding: 1rem;
        color: white;
        margin: 1rem 0;
    }

    .alert-warning {
        background: rgba(255, 152, 0, 0.2);
        border: 1px solid rgba(255, 152, 0, 0.5);
        border-radius: 12px;
        padding: 1rem;
        color: white;
        margin: 1rem 0;
    }

    .alert-danger {
        background: rgba(229, 57, 53, 0.2);
        border: 1px solid rgba(229, 57, 53, 0.5);
        border-radius: 12px;
        padding: 1rem;
        color: white;
        margin: 1rem 0;
        position: relative;
        overflow: hidden;
    }

    /* Animación de onda roja para peligro */
    .alert-danger::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        border-radius: 50%;
        background: rgba(229, 57, 53, 0.4);
        transform: translate(-50%, -50%);
        animation: pulse-wave-red 2s ease-out infinite;
        pointer-events: none;
        z-index: 0;
    }

    .alert-danger > * {
        position: relative;
        z-index: 1;
    }

    @keyframes pulse-wave-red {
        0% {
            width: 0;
            height: 0;
            opacity: 0.8;
        }
        50% {
            opacity: 0.4;
        }
        100% {
            width: 500px;
            height: 500px;
            opacity: 0;
        }
    }

    /* Animación de onda amarilla para precaución */
    .alert-warning {
        position: relative;
        overflow: hidden;
    }

    .alert-warning::before {
        content: '';
        position: absolute;
        top: 50%;
        left: 50%;
        width: 0;
        height: 0;
        border-radius: 50%;
        background: rgba(255, 152, 0, 0.4);
        transform: translate(-50%, -50%);
        animation: pulse-wave-yellow 2s ease-out infinite;
        pointer-events: none;
        z-index: 0;
    }

    .alert-warning > * {
        position: relative;
        z-index: 1;
    }

    @keyframes pulse-wave-yellow {
        0% {
            width: 0;
            height: 0;
            opacity: 0.8;
        }
        50% {
            opacity: 0.4;
        }
        100% {
            width: 500px;
            height: 500px;
            opacity: 0;
        }
    }

    /* Metric Cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.25);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        color: white;
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }

    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Hide Streamlit default elements */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }

    /* Error/Success Messages */
    .stAlert {
        background: rgba(229, 57, 53, 0.15) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(229, 57, 53, 0.3) !important;
        border-radius: 12px !important;
        color: white !important;
        padding: 0.75rem 1rem !important;
        font-size: 0.9rem !important;
    }

    .stAlert [data-testid="stMarkdownContainer"] {
        color: white !important;
    }

    /* Success messages */
    div[data-testid="stSuccess"] > div {
        background: rgba(0, 200, 83, 0.15) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(0, 200, 83, 0.3) !important;
        border-radius: 12px !important;
        color: white !important;
    }
</style>
    """,
    unsafe_allow_html=True
)

# -----------------------------------------------------------------------------
# Persistencia de datos
# -----------------------------------------------------------------------------
DATA_PATH = Path(__file__).with_name("finflow_users.json")
USERS_PATH = Path(__file__).with_name("finflow_auth.json")


def load_users() -> dict:
    """Cargar usuarios autenticados"""
    if USERS_PATH.exists():
        try:
            with USERS_PATH.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}


def save_users(users: dict) -> None:
    """Guardar usuarios autenticados"""
    with USERS_PATH.open("w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def load_user_data(user_email: str) -> dict:
    """Carga los datos financieros del usuario desde JSON"""
    if DATA_PATH.exists():
        try:
            with DATA_PATH.open("r", encoding="utf-8") as f:
                all_data = json.load(f)
                return all_data.get(user_email, {
                    'nombre': '',
                    'ingresos': 0,
                    'perfil': 'Moderado',
                    'movimientos': [],
                    'deudas': [],
                    'metas': []
                })
        except json.JSONDecodeError:
            return {
                'nombre': '',
                'ingresos': 0,
                'perfil': 'Moderado',
                'movimientos': [],
                'deudas': [],
                'metas': []
            }
    return {
        'nombre': '',
        'ingresos': 0,
        'perfil': 'Moderado',
        'movimientos': [],
        'deudas': [],
        'metas': []
    }


def save_user_data(user_email: str, user_data: dict) -> None:
    """Guarda los datos financieros del usuario en JSON"""
    all_data = {}
    if DATA_PATH.exists():
        try:
            with DATA_PATH.open("r", encoding="utf-8") as f:
                all_data = json.load(f)
        except json.JSONDecodeError:
            pass
    
    all_data[user_email] = user_data
    
    with DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)


def hash_password(password: str) -> str:
    """Genera hash SHA-256 de la contraseña"""
    return hashlib.sha256(password.encode()).hexdigest()


def validate_email(email: str) -> bool:
    """Valida formato de email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


# Funciones de análisis financiero

def clasificar_gasto_automatico(descripcion: str, monto: float) -> str:
    """Clasifica gastos por palabras clave en la descripción"""
    desc_lower = descripcion.lower()
    
    # Palabras clave por categoría
    keywords = {
        "Alimentación": ["comida", "restaurante", "super", "mercado", "despensa", "alimento", "café", "almuerzo", "cena"],
        "Transporte": ["uber", "taxi", "gasolina", "gas", "metro", "bus", "transporte", "estacionamiento", "parking"],
        "Vivienda": ["renta", "hipoteca", "casa", "departamento", "servicios", "luz", "agua", "internet", "teléfono"],
        "Servicios": ["luz", "agua", "internet", "teléfono", "cable", "streaming", "netflix", "spotify"],
        "Salud": ["farmacia", "médico", "doctor", "hospital", "medicina", "seguro", "gym", "gimnasio"],
        "Educación": ["escuela", "universidad", "curso", "libro", "material", "colegiatura", "matrícula"],
        "Entretenimiento": ["cine", "película", "juego", "videojuego", "fiesta", "evento", "concierto"],
        "Compras": ["ropa", "zapatos", "tienda", "amazon", "compra", "shopping", "mall"],
        "Tecnología": ["celular", "computadora", "laptop", "tablet", "software", "app", "suscripción"],
        "Viajes": ["vuelo", "hotel", "viaje", "vacaciones", "turismo", "avión"],
        "Ahorro": ["ahorro", "inversión", "depósito", "fondo"],
        "Otros": []
    }
    
    for categoria, palabras in keywords.items():
        if any(palabra in desc_lower for palabra in palabras):
            return categoria
    
    # Si no coincide, clasificar por monto
    if monto > 5000:
        return "Vivienda"
    elif monto > 1000:
        return "Compras"
    else:
        return "Otros"


def predecir_deudas(user_data: dict) -> dict:
    """Calcula proyección de pagos de deudas a futuro"""
    deudas = user_data.get('deudas', [])
    if not deudas:
        return {'proyeccion_meses': [], 'total_proyectado': 0}
    
    proyeccion = []
    hoy = datetime.now()
    
    for deuda in deudas:
        saldo = deuda.get('saldo', 0)
        pago_mensual = deuda.get('pago_mensual', 0)
        tasa = deuda.get('tasa', 0) / 100 / 12  # Tasa mensual
        
        meses_restantes = []
        saldo_actual = saldo
        
        for mes in range(1, 13):  # Proyectar 12 meses
            if saldo_actual <= 0:
                break
            
            interes = saldo_actual * tasa
            amortizacion = pago_mensual - interes
            saldo_actual = max(0, saldo_actual - amortizacion)
            
            fecha_proyeccion = (hoy + timedelta(days=30*mes)).strftime('%Y-%m')
            meses_restantes.append({
                'mes': fecha_proyeccion,
                'saldo': round(saldo_actual, 2),
                'interes': round(interes, 2),
                'amortizacion': round(amortizacion, 2)
            })
        
        proyeccion.append({
            'tipo': deuda.get('tipo', 'Deuda'),
            'proyeccion': meses_restantes
        })
    
    total_proyectado = sum(
        sum(m['saldo'] for m in p['proyeccion']) 
        for p in proyeccion
    )
    
    return {
        'proyeccion_meses': proyeccion,
        'total_proyectado': round(total_proyectado, 2)
    }


def recomendar_inversiones(user_data: dict) -> list:
    """Recomendaciones de inversiones basadas en perfil y capacidad"""
    ingresos = user_data.get('ingresos', 0)
    perfil = user_data.get('perfil', 'Moderado')
    movimientos = user_data.get('movimientos', [])
    
    if not movimientos:
        return []
    
    df = pd.DataFrame(movimientos)
    gastos_mensuales = df[df['tipo'] == 'Gasto']['monto'].sum() / max(1, len(df[df['tipo'] == 'Gasto'].groupby(df['fecha'].str[:7])))
    capacidad_ahorro = ingresos - gastos_mensuales
    
    recomendaciones = []
    
    if capacidad_ahorro > 0:
        if perfil == 'Conservador':
            recomendaciones.append({
                'tipo': 'Cuenta de Ahorro',
                'monto_sugerido': round(capacidad_ahorro * 0.3, 2),
                'rendimiento_esperado': 4.5,
                'riesgo': 'Bajo',
                'razon': 'Seguro y líquido para emergencias'
            })
            recomendaciones.append({
                'tipo': 'CETES',
                'monto_sugerido': round(capacidad_ahorro * 0.5, 2),
                'rendimiento_esperado': 11.0,
                'riesgo': 'Bajo',
                'razon': 'Inversión gubernamental segura'
            })
        elif perfil == 'Moderado':
            recomendaciones.append({
                'tipo': 'Fondos Indexados',
                'monto_sugerido': round(capacidad_ahorro * 0.4, 2),
                'rendimiento_esperado': 12.0,
                'riesgo': 'Medio',
                'razon': 'Diversificación con riesgo controlado'
            })
            recomendaciones.append({
                'tipo': 'CETES',
                'monto_sugerido': round(capacidad_ahorro * 0.3, 2),
                'rendimiento_esperado': 11.0,
                'riesgo': 'Bajo',
                'razon': 'Base segura de tu portafolio'
            })
        else:  # Agresivo
            recomendaciones.append({
                'tipo': 'Acciones Individuales',
                'monto_sugerido': round(capacidad_ahorro * 0.5, 2),
                'rendimiento_esperado': 18.0,
                'riesgo': 'Alto',
                'razon': 'Mayor potencial de crecimiento'
            })
            recomendaciones.append({
                'tipo': 'ETF Sectoriales',
                'monto_sugerido': round(capacidad_ahorro * 0.3, 2),
                'rendimiento_esperado': 15.0,
                'riesgo': 'Medio-Alto',
                'razon': 'Exposición a sectores de crecimiento'
            })
    
    return recomendaciones


def calcular_sobreendeudamiento(user_data: dict) -> dict:
    """Calcular nivel de sobreendeudamiento"""
    ingresos = user_data.get('ingresos', 0)
    deudas = user_data.get('deudas', [])
    movimientos = user_data.get('movimientos', [])
    
    if ingresos == 0:
        return {'nivel': 'Sin datos', 'ratio': 0, 'alertas': []}
    
    # Calcular pagos mensuales totales
    pagos_mensuales = sum(d.get('pago_mensual', 0) for d in deudas)
    
    # Calcular gastos mensuales promedio
    if movimientos:
        df = pd.DataFrame(movimientos)
        df['fecha_dt'] = pd.to_datetime(df['fecha'])
        ultimos_3_meses = df[df['fecha_dt'] >= df['fecha_dt'].max() - timedelta(days=90)]
        gastos_mensuales = ultimos_3_meses[ultimos_3_meses['tipo'] == 'Gasto']['monto'].sum() / 3
    else:
        gastos_mensuales = 0
    
    # Ratio de deuda sobre ingresos
    ratio_deuda = (pagos_mensuales / ingresos) * 100 if ingresos > 0 else 0
    
    # Ratio de gastos sobre ingresos
    ratio_gastos = (gastos_mensuales / ingresos) * 100 if ingresos > 0 else 0
    
    # Ratio total de compromisos
    ratio_total = ratio_deuda + ratio_gastos
    
    alertas = []
    nivel = 'Saludable'
    
    if ratio_total > 80:
        nivel = 'Crítico'
        alertas.append('Tus compromisos financieros superan el 80% de tus ingresos. Urgente revisar gastos y deudas.')
    elif ratio_total > 60:
        nivel = 'Alto'
        alertas.append('Tus compromisos financieros superan el 60% de tus ingresos. Considera reducir gastos.')
    elif ratio_total > 40:
        nivel = 'Moderado'
        alertas.append('Tus compromisos financieros están en el 40-60%. Mantén control sobre tus gastos.')
    elif ratio_deuda > 35:
        nivel = 'Atención'
        alertas.append('Tus pagos de deuda superan el 35% de tus ingresos. Considera refinanciar.')
    
    return {
        'nivel': nivel,
        'ratio_deuda': round(ratio_deuda, 2),
        'ratio_gastos': round(ratio_gastos, 2),
        'ratio_total': round(ratio_total, 2),
        'pagos_mensuales': round(pagos_mensuales, 2),
        'gastos_mensuales': round(gastos_mensuales, 2),
        'alertas': alertas
    }


def predecir_flujo_financiero(user_data: dict, meses: int = 6) -> pd.DataFrame:
    """Predicción de flujo financiero futuro"""
    movimientos = user_data.get('movimientos', [])
    ingresos = user_data.get('ingresos', 0)
    
    if not movimientos:
        return pd.DataFrame()
    
    df = pd.DataFrame(movimientos)
    df['fecha_dt'] = pd.to_datetime(df['fecha'])
    df['monto_signed'] = df.apply(lambda row: row['monto'] if row['tipo'] == 'Ingreso' else -row['monto'], axis=1)
    
    # Calcular promedios mensuales
    df_mensual = df.resample('MS', on='fecha_dt')['monto_signed'].sum().reset_index()
    
    if len(df_mensual) < 2:
        return pd.DataFrame()
    
    ingreso_promedio = df_mensual[df_mensual['monto_signed'] > 0]['monto_signed'].mean() if (df_mensual['monto_signed'] > 0).any() else ingresos
    gasto_promedio = abs(df_mensual[df_mensual['monto_signed'] < 0]['monto_signed'].mean()) if (df_mensual['monto_signed'] < 0).any() else 0
    
    # Proyección futura
    hoy = datetime.now()
    proyeccion = []
    saldo_actual = sum(df['monto_signed'])
    
    for i in range(1, meses + 1):
        fecha_proyeccion = (hoy + timedelta(days=30*i)).strftime('%Y-%m')
        ingreso_proyectado = ingreso_promedio if ingreso_promedio > 0 else ingresos
        gasto_proyectado = gasto_promedio
        flujo_neto = ingreso_proyectado - gasto_proyectado
        saldo_actual += flujo_neto
        
        proyeccion.append({
            'Mes': fecha_proyeccion,
            'Ingreso Proyectado': round(ingreso_proyectado, 2),
            'Gasto Proyectado': round(gasto_proyectado, 2),
            'Flujo Neto': round(flujo_neto, 2),
            'Saldo Acumulado': round(saldo_actual, 2)
        })
    
    return pd.DataFrame(proyeccion)


def metodo_sueldo(user_data: dict) -> dict:
    """Método de distribución de sueldo (ej: 3000 para gastos de casa)"""
    ingresos = user_data.get('ingresos', 0)
    movimientos = user_data.get('movimientos', [])
    
    if ingresos == 0:
        return {'distribucion': {}, 'recomendaciones': []}
    
    # Calcular gastos por categoría
    if movimientos:
        df = pd.DataFrame(movimientos)
        gastos_por_categoria = df[df['tipo'] == 'Gasto'].groupby('categoria')['monto'].sum().to_dict()
    else:
        gastos_por_categoria = {}
    
    # Distribución recomendada (regla 50/30/20)
    necesidades = ingresos * 0.50
    deseos = ingresos * 0.30
    ahorro = ingresos * 0.20
    
    # Categorías por tipo
    categorias_necesidades = ['Alimentación', 'Transporte', 'Vivienda', 'Servicios', 'Salud']
    categorias_deseos = ['Entretenimiento', 'Compras', 'Tecnología', 'Viajes']
    
    gasto_necesidades = sum(gastos_por_categoria.get(cat, 0) for cat in categorias_necesidades)
    gasto_deseos = sum(gastos_por_categoria.get(cat, 0) for cat in categorias_deseos)
    
    recomendaciones = []
    
    if gasto_necesidades > necesidades:
        recomendaciones.append(f'Gastas ${gasto_necesidades:,.2f} en necesidades, pero lo recomendado es ${necesidades:,.2f}. Reduce ${gasto_necesidades - necesidades:,.2f}.')
    
    if gasto_deseos > deseos:
        recomendaciones.append(f'Gastas ${gasto_deseos:,.2f} en deseos, pero lo recomendado es ${deseos:,.2f}. Reduce ${gasto_deseos - deseos:,.2f}.')
    
    return {
        'distribucion': {
            'Necesidades (50%)': round(necesidades, 2),
            'Deseos (30%)': round(deseos, 2),
            'Ahorro (20%)': round(ahorro, 2)
        },
        'gastos_actuales': {
            'Necesidades': round(gasto_necesidades, 2),
            'Deseos': round(gasto_deseos, 2),
            'Ahorro': round(ingresos - gasto_necesidades - gasto_deseos, 2)
        },
        'recomendaciones': recomendaciones
    }


def generar_reporte_csv(user_data: dict, user_email: str) -> str:
    """Generar reporte CSV con todos los datos financieros"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"reporte_financiero_{timestamp}.csv"
    
    # Crear datos para CSV
    rows = []
    
    # Información del usuario
    rows.append(['Tipo', 'Categoría', 'Descripción', 'Monto', 'Fecha'])
    
    # Movimientos
    for mov in user_data.get('movimientos', []):
        rows.append([
            mov.get('tipo', ''),
            mov.get('categoria', ''),
            mov.get('descripcion', ''),
            mov.get('monto', 0),
            mov.get('fecha', '')
        ])
    
    # Deudas
    for deuda in user_data.get('deudas', []):
        rows.append([
            'Deuda',
            deuda.get('tipo', ''),
            f"Saldo: {deuda.get('saldo', 0)}, Pago mensual: {deuda.get('pago_mensual', 0)}",
            deuda.get('saldo', 0),
            deuda.get('fecha', '')
        ])
    
    # Escribir CSV
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerows(rows)
    
    return filename


def generar_reporte_pdf(user_data: dict, user_email: str) -> str:
    """Generar reporte PDF completo"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"reporte_financiero_{timestamp}.pdf"
    
    # Crear documento PDF
    doc = SimpleDocTemplate(filename, pagesize=A4)
    story = []
    styles = getSampleStyleSheet()
    
    # Estilo personalizado
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#004481'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    # Título
    story.append(Paragraph("Reporte Financiero - FinFlow", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Información del usuario
    story.append(Paragraph(f"<b>Usuario:</b> {user_data.get('nombre', 'N/A')}", styles['Normal']))
    story.append(Paragraph(f"<b>Email:</b> {user_email}", styles['Normal']))
    story.append(Paragraph(f"<b>Fecha del reporte:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Resumen financiero
    ingresos = user_data.get('ingresos', 0)
    movimientos = user_data.get('movimientos', [])
    deudas = user_data.get('deudas', [])
    
    if movimientos:
        df = pd.DataFrame(movimientos)
        total_ingresos = df[df['tipo'] == 'Ingreso']['monto'].sum()
        total_gastos = df[df['tipo'] == 'Gasto']['monto'].sum()
        flujo_neto = total_ingresos - total_gastos
    else:
        total_ingresos = 0
        total_gastos = 0
        flujo_neto = 0
    
    story.append(Paragraph("<b>Resumen Financiero</b>", styles['Heading2']))
    resumen_data = [
        ['Concepto', 'Monto'],
        ['Ingresos Totales', f"${total_ingresos:,.2f}"],
        ['Gastos Totales', f"${total_gastos:,.2f}"],
        ['Flujo Neto', f"${flujo_neto:,.2f}"],
        ['Ingresos Mensuales', f"${ingresos:,.2f}"]
    ]
    
    resumen_table = Table(resumen_data, colWidths=[4*inch, 2*inch])
    resumen_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#004481')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(resumen_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Deudas
    if deudas:
        story.append(Paragraph("<b>Deudas Registradas</b>", styles['Heading2']))
        deudas_data = [['Tipo', 'Saldo', 'Pago Mensual', 'Tasa %']]
        for deuda in deudas:
            deudas_data.append([
                deuda.get('tipo', ''),
                f"${deuda.get('saldo', 0):,.2f}",
                f"${deuda.get('pago_mensual', 0):,.2f}",
                f"{deuda.get('tasa', 0)}%"
            ])
        
        deudas_table = Table(deudas_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1*inch])
        deudas_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#004481')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(deudas_table)
        story.append(Spacer(1, 0.3*inch))
    
    # Análisis
    sobreendeudamiento = calcular_sobreendeudamiento(user_data)
    story.append(Paragraph("<b>Análisis de Sobreendeudamiento</b>", styles['Heading2']))
    story.append(Paragraph(f"Nivel: {sobreendeudamiento['nivel']}", styles['Normal']))
    story.append(Paragraph(f"Ratio de deuda: {sobreendeudamiento['ratio_deuda']}%", styles['Normal']))
    story.append(Paragraph(f"Ratio total: {sobreendeudamiento['ratio_total']}%", styles['Normal']))
    
    # Construir PDF
    doc.build(story)
    
    return filename


# -----------------------------------------------------------------------------
# Inicialización de sesión
# -----------------------------------------------------------------------------
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user_email = None
    st.session_state.current_step = 1
    st.session_state.user_data = {}

# -----------------------------------------------------------------------------
# Sistema de autenticación
# -----------------------------------------------------------------------------
if not st.session_state.authenticated:
    # Ocultar elementos de Streamlit para centrar el login
    st.markdown(
        """
        <style>
            .main .block-container {
                padding-top: 0;
                padding-bottom: 0;
            }
            .stApp > div {
                padding-top: 0;
            }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    # Logo arriba
    st.markdown(
        """
        <div class="app-logo">FinFlow</div>
        """,
        unsafe_allow_html=True
    )
    
    # Burbujas de jabón
    st.markdown(
        """
        <div class="bubbles-container">
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
            <div class="bubble"></div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Centrar el login con CSS
    st.markdown(
        """
        <div class="login-wrapper">
            <div class="login-container">
        """,
        unsafe_allow_html=True
    )

    # Estilos para tabs más elegantes
    st.markdown(
        """
        <style>
            .stTabs [data-baseweb="tab-list"] {
                gap: 0.3rem;
                background: rgba(255, 255, 255, 0.04);
                border-radius: 8px;
                padding: 0.2rem;
                margin-bottom: 1rem;
            }

            .stTabs [data-baseweb="tab"] {
                background: transparent;
                border: none;
                border-radius: 6px;
                padding: 0.45rem 0.85rem;
                font-weight: 400;
                font-size: 0.8rem;
                color: rgba(255, 255, 255, 0.55);
                transition: all 0.2s ease;
            }

            .stTabs [aria-selected="true"] {
                background: rgba(255, 255, 255, 0.12);
                backdrop-filter: blur(8px);
                color: white;
                box-shadow: 0 1px 4px rgba(0, 0, 0, 0.12);
                font-weight: 500;
            }

            .stTabs [data-baseweb="tab-panel"] {
                padding: 0;
            }

            .stForm {
                background: transparent;
                border: none;
                padding: 0;
            }

            .stForm > div {
                background: transparent;
            }

            h3 {
                display: none;
            }

            /* Espaciado ultra compacto */
            .stTextInput,
            .stNumberInput,
            .stSelectbox {
                margin-bottom: 0.7rem;
            }

            .stButton {
                margin-top: 0.4rem;
            }

            /* Ocultar elementos innecesarios */
            .stForm {
                margin-top: 0;
            }

            /* Mejorar estética general */
            .element-container {
                margin-bottom: 0.5rem;
            }
        </style>
        """,
        unsafe_allow_html=True
    )

    tab1, tab2 = st.tabs(["Iniciar Sesión", "Crear Cuenta"])

    with tab1:
        with st.form("login_form"):
            email = st.text_input("Correo electrónico", placeholder="tu@email.com", key="login_email")
            password = st.text_input("Contraseña", type="password", placeholder="••••••••", key="login_password")
            login_button = st.form_submit_button("Iniciar Sesión", use_container_width=True)

            if login_button:
                if not email or not password:
                    st.error("Por favor completa todos los campos")
                elif not validate_email(email):
                    st.error("Correo electrónico inválido")
                else:
                    users = load_users()
                    hashed_pwd = hash_password(password)
                    
                    if email in users and users[email]['password'] == hashed_pwd:
                        st.session_state.authenticated = True
                        st.session_state.user_email = email
                        st.session_state.user_data = load_user_data(email)
                        st.rerun()
                    else:
                        st.error("Correo o contraseña incorrectos")

    with tab2:
        with st.form("register_form"):
            email = st.text_input("Correo electrónico", placeholder="tu@email.com", key="reg_email")
            password = st.text_input("Contraseña", type="password", placeholder="••••••••", key="reg_password")
            password_confirm = st.text_input("Confirmar contraseña", type="password", placeholder="••••••••", key="reg_password_confirm")
            register_button = st.form_submit_button("Crear Cuenta", use_container_width=True)

            if register_button:
                if not email or not password or not password_confirm:
                    st.error("Por favor completa todos los campos")
                elif not validate_email(email):
                    st.error("Correo electrónico inválido")
                elif password != password_confirm:
                    st.error("Las contraseñas no coinciden")
                elif len(password) < 6:
                    st.error("La contraseña debe tener al menos 6 caracteres")
                else:
                    users = load_users()
                    if email in users:
                        st.error("Este correo ya está registrado. Inicia sesión en su lugar.")
                    else:
                        users[email] = {
                            'password': hash_password(password),
                            'created_at': datetime.now().isoformat()
                        }
                        save_users(users)
                        # Crear datos iniciales para el usuario
                        initial_data = {
                            'nombre': '',
                            'ingresos': 0,
                            'perfil': 'Moderado',
                            'movimientos': [],
                            'deudas': [],
                            'metas': []
                        }
                        save_user_data(email, initial_data)
                        st.success("✅ Cuenta creada exitosamente. Inicia sesión ahora.")
                        st.balloons()

    st.markdown("</div></div>", unsafe_allow_html=True)

else:
    # Usuario autenticado - Aplicación principal
    user_data = st.session_state.user_data
    user_email = st.session_state.user_email

    # CSS para asegurar que el sidebar siempre sea accesible
    st.markdown(
        """
        <style>
            /* Asegurar que el botón nativo del sidebar siempre esté visible */
            button[data-testid="baseButton-header"] {
                display: block !important;
                visibility: visible !important;
                z-index: 1000 !important;
                background: rgba(0, 68, 129, 0.9) !important;
                backdrop-filter: blur(10px) !important;
                border: 1px solid rgba(255, 255, 255, 0.2) !important;
                border-radius: 8px !important;
                color: white !important;
            }
            
            button[data-testid="baseButton-header"]:hover {
                background: rgba(0, 115, 230, 0.95) !important;
            }
            
            /* Asegurar que el sidebar siempre sea accesible */
            [data-testid="stSidebar"] {
                min-width: 21rem !important;
            }
            
            /* Mensaje informativo */
            .menu-info {
                position: fixed;
                top: 60px;
                left: 20px;
                background: rgba(0, 68, 129, 0.8);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 8px;
                padding: 8px 12px;
                color: white;
                font-size: 0.75rem;
                z-index: 998;
                display: none;
            }
        </style>
        <div class="menu-info" id="menu-info">
            💡 Usa el botón ☰ en la esquina superior para abrir/cerrar el menú
        </div>
        <script>
            // Mostrar mensaje informativo al cargar
            setTimeout(() => {
                const info = document.getElementById('menu-info');
                if (info) {
                    info.style.display = 'block';
                    setTimeout(() => {
                        info.style.display = 'none';
                    }, 5000);
                }
            }, 1000);
        </script>
        """,
        unsafe_allow_html=True
    )

    # Sidebar con información del usuario
    with st.sidebar:
        st.markdown(
            f"""
            <div class="glass-card">
                <h3 style="color: white; margin-bottom: 1rem;">{user_data.get('nombre', 'Usuario') if user_data.get('nombre') else 'Usuario'}</h3>
                <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem;">{user_email}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown("---")
        st.markdown("### Navegación")
        
        # Inicializar page en session_state si no existe
        if 'current_page' not in st.session_state:
            st.session_state.current_page = "Dashboard"
        
        page = st.radio(
            "Selecciona una sección",
            ["Dashboard", "Método de Sueldo", "Movimientos", "Deudas", "Previsión de Deudas", 
             "Recomendaciones", "Flujo Financiero", "BI Avanzado", "Reportes"],
            index=["Dashboard", "Método de Sueldo", "Movimientos", "Deudas", "Previsión de Deudas", 
                   "Recomendaciones", "Flujo Financiero", "Reportes"].index(st.session_state.current_page) 
                   if st.session_state.current_page in ["Dashboard", "Método de Sueldo", "Movimientos", "Deudas", "Previsión de Deudas", 
                                                        "Recomendaciones", "Flujo Financiero", "Reportes"] else 0,
            label_visibility="collapsed",
            key="nav_radio"
        )
        
        st.session_state.current_page = page
        
        st.markdown("---")
        st.markdown(
            """
            <p style="color: rgba(255,255,255,0.6); font-size: 0.75rem; text-align: center; margin-top: 1rem;">
                Si cierras este menú, usa el botón "☰ Menú" en la esquina superior izquierda para abrirlo de nuevo.
            </p>
            """,
            unsafe_allow_html=True
        )
        st.markdown("---")
        
        if st.button("Cerrar Sesión", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user_email = None
            st.session_state.user_data = {}
            st.session_state.current_step = 1
            st.rerun()
    
    # Usar la página del session_state
    page = st.session_state.current_page

    # -----------------------------------------------------------------------------
    # Flujo guiado paso a paso
    # -----------------------------------------------------------------------------
    CATEGORY_MAP = {
        "Alimentación": "Necesario",
        "Transporte": "Necesario",
        "Vivienda": "Necesario",
        "Servicios": "Necesario",
        "Salud": "Necesario",
        "Educación": "Inversión",
        "Entretenimiento": "Variable",
        "Compras": "Variable",
        "Tecnología": "Variable",
        "Viajes": "Variable",
        "Ahorro": "Objetivo",
        "Otros": "Variable"
    }

    CATEGORY_ICONS = {
        "Alimentación": "🥗",
        "Transporte": "🚌",
        "Vivienda": "🏡",
        "Servicios": "💡",
        "Salud": "🩺",
        "Educación": "📚",
        "Entretenimiento": "🎮",
        "Compras": "🛍️",
        "Tecnología": "💻",
        "Viajes": "✈️",
        "Ahorro": "💰",
        "Otros": "📦"
    }

    # Determinar paso actual basado en datos completados (solo para onboarding)
    if not user_data.get('nombre'):
        current_step = 1
    elif user_data.get('ingresos', 0) == 0:
        current_step = 2
    elif len(user_data.get('movimientos', [])) == 0:
        current_step = 3
    else:
        current_step = 4

    st.session_state.current_step = current_step

    # Mostrar indicador de pasos solo si está en onboarding
    if current_step < 4:
        steps = [
            ("1", "Tu Nombre"),
            ("2", "Tus Ingresos"),
            ("3", "Tus Gastos"),
            ("4", "Dashboard")
        ]

        st.markdown(
            """
            <div class="step-indicator">
            """ + "".join([
                f'<div class="step {"active" if i+1 == current_step else "completed" if i+1 < current_step else ""}">{step[0]}</div>'
                for i, step in enumerate(steps)
            ]) + """
            </div>
            """,
            unsafe_allow_html=True
        )

    # -----------------------------------------------------------------------------
    # Paso 1: Nombre
    # -----------------------------------------------------------------------------
    if current_step == 1:
        st.markdown(
            """
            <div class="glass-container">
                <h2 style="color: white; text-align: center; margin-bottom: 1rem;">👋 ¡Hola! Empecemos por conocerte</h2>
                <p style="color: rgba(255,255,255,0.9); text-align: center; font-size: 1.1rem;">
                    Para personalizar tu experiencia, necesitamos saber cómo te llamas.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.form("nombre_form"):
            nombre = st.text_input(
                "¿Cuál es tu nombre completo?",
                value=user_data.get('nombre', ''),
                placeholder="Ej: María González"
            )
            submit_nombre = st.form_submit_button("✅ Continuar", use_container_width=True)

            if submit_nombre:
                if nombre.strip():
                    user_data['nombre'] = nombre.strip()
                    save_user_data(user_email, user_data)
                    st.session_state.user_data = user_data
                    st.success("✅ Nombre guardado")
                    st.rerun()
                else:
                    st.error("Por favor ingresa tu nombre")

    # -----------------------------------------------------------------------------
    # Paso 2: Ingresos
    # -----------------------------------------------------------------------------
    elif current_step == 2:
        st.markdown(
            """
            <div class="glass-container">
                <h2 style="color: white; text-align: center; margin-bottom: 1rem;">💰 Cuéntanos sobre tus ingresos</h2>
                <p style="color: rgba(255,255,255,0.9); text-align: center; font-size: 1.1rem;">
                    Esto nos ayuda a calcular cuánto puedes ahorrar y qué gastos son adecuados para ti.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.form("ingresos_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                ingresos = st.number_input(
                    "¿Cuánto ganas al mes? (después de impuestos)",
                    min_value=0.0,
                    value=float(user_data.get('ingresos', 0)),
                    step=100.0,
                    help="Ingresa el dinero que recibes mensualmente después de deducciones"
                )
            
            with col2:
                perfil = st.selectbox(
                    "¿Cómo describes tu perfil financiero?",
                    ["Conservador", "Moderado", "Agresivo"],
                    index=["Conservador", "Moderado", "Agresivo"].index(user_data.get('perfil', 'Moderado')),
                    help="Conservador: prefieres seguridad. Moderado: equilibrio. Agresivo: buscas mayores rendimientos"
                )

            submit_ingresos = st.form_submit_button("✅ Guardar Ingresos", use_container_width=True)

            if submit_ingresos:
                if ingresos > 0:
                    user_data['ingresos'] = float(ingresos)
                    user_data['perfil'] = perfil
                    save_user_data(user_email, user_data)
                    st.session_state.user_data = user_data
                    st.success(f"✅ Perfecto, {user_data['nombre']}. Tus ingresos han sido guardados.")
                    st.rerun()
                else:
                    st.error("Por favor ingresa un monto válido mayor a cero")

    # -----------------------------------------------------------------------------
    # Paso 3: Gastos y Movimientos
    # -----------------------------------------------------------------------------
    elif current_step == 3:
        st.markdown(
            """
            <div class="glass-container">
                <h2 style="color: white; text-align: center; margin-bottom: 1rem;">📝 Registra tus movimientos</h2>
                <p style="color: rgba(255,255,255,0.9); text-align: center; font-size: 1.1rem;">
                    Empieza registrando tus ingresos y gastos. Esto nos ayudará a entender tu flujo de dinero.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        tab1, tab2 = st.tabs(["➕ Agregar Movimiento", "📊 Ver Mis Movimientos"])

        with tab1:
            with st.form("movimiento_form"):
                tipo = st.radio(
                    "¿Qué tipo de movimiento es?",
                    ["Ingreso 💰", "Gasto 💸"],
                    horizontal=True
                )
                tipo_real = "Ingreso" if "Ingreso" in tipo else "Gasto"

                col1, col2 = st.columns(2)
                with col1:
                    fecha = st.date_input("Fecha", value=date.today())
                with col2:
                    categoria = st.selectbox(
                        "Categoría",
                        list(CATEGORY_MAP.keys()),
                        format_func=lambda x: f"{CATEGORY_ICONS[x]} {x}"
                    )

                descripcion = st.text_input(
                    "Descripción",
                    placeholder="Ej: Pago de servicios" if tipo_real == "Gasto" else "Ej: Salario mensual"
                )
                monto = st.number_input(
                    "Monto",
                    min_value=0.01,
                    value=100.0,
                    step=50.0,
                    format="%.2f"
                )

                submit_mov = st.form_submit_button("💾 Guardar Movimiento", use_container_width=True)

                if submit_mov:
                    nuevo_mov = {
                        'fecha': fecha.strftime('%Y-%m-%d'),
                        'tipo': tipo_real,
                        'categoria': categoria,
                        'descripcion': descripcion,
                        'monto': float(monto)
                    }
                    if 'movimientos' not in user_data:
                        user_data['movimientos'] = []
                    user_data['movimientos'].append(nuevo_mov)
                    save_user_data(user_email, user_data)
                    st.session_state.user_data = user_data
                    st.success("✅ Movimiento guardado exitosamente")
                    st.rerun()

        with tab2:
            if user_data.get('movimientos'):
                df_mov = pd.DataFrame(user_data['movimientos'])
                df_mov['fecha_dt'] = pd.to_datetime(df_mov['fecha'])
                df_mov = df_mov.sort_values('fecha_dt', ascending=False)

                st.dataframe(
                    df_mov[['fecha', 'tipo', 'categoria', 'descripcion', 'monto']],
                    use_container_width=True,
                    hide_index=True
                )

                # Botón para continuar al dashboard
                if st.button("✅ Continuar al Dashboard", use_container_width=True):
                    st.session_state.current_step = 4
                    st.rerun()
            else:
                st.info("Aún no has registrado movimientos. Agrega uno en la pestaña 'Agregar Movimiento'")

    # -----------------------------------------------------------------------------
    # Paso 4: Dashboard y Análisis (Sistema completo)
    # -----------------------------------------------------------------------------
    else:
        # Si está en onboarding, mostrar dashboard básico
        if current_step == 4 and 'page' not in locals():
            page = "Dashboard"
        
        # Sistema de navegación principal
        if page == "Dashboard":
            # Header principal
            st.markdown(
            f"""
            <div class="glass-container">
                <h1 style="color: white; text-align: center; margin-bottom: 0.5rem;">
                    Dashboard de {user_data.get('nombre', 'Usuario')}
                </h1>
                <p style="color: rgba(255,255,255,0.9); text-align: center;">
                    Vista general de tu situación financiera. Usa el menú lateral para acceder a análisis avanzados.
                </p>
                <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                    <strong>Beneficio:</strong> Obtén una visión completa de tus finanzas en un solo lugar. 
                    Identifica patrones, detecta oportunidades de ahorro y toma decisiones informadas sobre tu dinero.
                </p>
            </div>
            """,
            unsafe_allow_html=True
            )

            # Métricas principales
            if user_data.get('movimientos'):
                df_mov = pd.DataFrame(user_data['movimientos'])
                df_mov['fecha_dt'] = pd.to_datetime(df_mov['fecha'])
                df_mov['monto_signed'] = df_mov.apply(
                    lambda row: row['monto'] if row['tipo'] == 'Ingreso' else -row['monto'],
                    axis=1
                )

                total_ingresos = df_mov[df_mov['tipo'] == 'Ingreso']['monto'].sum()
                total_gastos = df_mov[df_mov['tipo'] == 'Gasto']['monto'].sum()
                flujo_neto = total_ingresos - total_gastos
                ingresos_mensuales = user_data.get('ingresos', 0)

                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-label">Ingresos Totales</div>
                            <div class="metric-value">${total_ingresos:,.2f}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                with col2:
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-label">Gastos Totales</div>
                            <div class="metric-value">${total_gastos:,.2f}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                with col3:
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-label">Flujo Neto</div>
                            <div class="metric-value" style="color: {'#00C853' if flujo_neto >= 0 else '#E53935'}">
                                ${flujo_neto:,.2f}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                with col4:
                    capacidad_ahorro = (flujo_neto / ingresos_mensuales * 100) if ingresos_mensuales > 0 else 0
                    st.markdown(
                        f"""
                        <div class="metric-card">
                            <div class="metric-label">Capacidad de Ahorro</div>
                            <div class="metric-value">{capacidad_ahorro:.1f}%</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                # Gráficos
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown(
                        '<div class="glass-card">',
                        unsafe_allow_html=True
                    )
                    st.subheader("Distribución de Gastos")
                    if (df_mov['tipo'] == 'Gasto').any():
                        gastos = df_mov[df_mov['tipo'] == 'Gasto']
                        fig = px.pie(
                            gastos,
                            values='monto',
                            names='categoria',
                            color_discrete_sequence=px.colors.qualitative.Set3
                        )
                        fig.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white'
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("Agrega gastos para ver la distribución")
                    st.markdown('</div>', unsafe_allow_html=True)

                with col2:
                    st.markdown(
                        '<div class="glass-card">',
                        unsafe_allow_html=True
                    )
                    st.subheader("Flujo de Dinero")
                    if len(df_mov) > 0:
                        df_temporal = df_mov.resample('MS', on='fecha_dt')['monto_signed'].sum().reset_index()
                        fig = px.bar(
                            df_temporal,
                            x='fecha_dt',
                            y='monto_signed',
                            color='monto_signed',
                            color_continuous_scale='RdYlGn',
                            labels={'fecha_dt': 'Mes', 'monto_signed': 'Flujo Neto'}
                        )
                        fig.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='white'
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("Agrega movimientos para ver el flujo")
                    st.markdown('</div>', unsafe_allow_html=True)

            # KPIs Avanzados en Tiempo Real
            st.markdown(
                '<div class="glass-card">',
                unsafe_allow_html=True
            )
            st.subheader("📊 KPIs en Tiempo Real")
            st.markdown(
                """
                <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem; margin-bottom: 1rem;">
                    <strong>Indicadores Clave de Rendimiento:</strong> Métricas avanzadas que monitorean tu salud financiera en tiempo real.
                </p>
                """,
                unsafe_allow_html=True
            )
            
            # Calcular KPIs avanzados
            if ingresos_mensuales > 0:
                ratio_gasto_ingreso = (total_gastos / ingresos_mensuales) * 100
                capacidad_ahorro = (flujo_neto / ingresos_mensuales * 100) if ingresos_mensuales > 0 else 0
                ratio_deuda = sum(d.get('pago_mensual', 0) for d in user_data.get('deudas', [])) / ingresos_mensuales * 100 if ingresos_mensuales > 0 else 0
                
                # KPI: Tasa de crecimiento de ingresos
                if len(df_mov[df_mov['tipo'] == 'Ingreso']) > 1:
                    ingresos_por_mes = df_mov[df_mov['tipo'] == 'Ingreso'].groupby(df_mov['fecha_dt'].dt.to_period('M'))['monto'].sum()
                    if len(ingresos_por_mes) > 1:
                        crecimiento_ingresos = ((ingresos_por_mes.iloc[-1] - ingresos_por_mes.iloc[-2]) / ingresos_por_mes.iloc[-2] * 100) if ingresos_por_mes.iloc[-2] > 0 else 0
                    else:
                        crecimiento_ingresos = 0
                else:
                    crecimiento_ingresos = 0
                
                # KPI: Eficiencia de gastos (gastos necesarios vs variables)
                if (df_mov['tipo'] == 'Gasto').any():
                    gastos = df_mov[df_mov['tipo'] == 'Gasto']
                    categorias_necesarias = ['Alimentación', 'Transporte', 'Vivienda', 'Servicios', 'Salud']
                    gastos_necesarios = gastos[gastos['categoria'].isin(categorias_necesarias)]['monto'].sum()
                    gastos_variables = gastos[~gastos['categoria'].isin(categorias_necesarias)]['monto'].sum()
                    eficiencia_gastos = (gastos_necesarios / total_gastos * 100) if total_gastos > 0 else 0
                else:
                    eficiencia_gastos = 0
                
                # Mostrar KPIs en columnas
                kpi_cols = st.columns(5)
                with kpi_cols[0]:
                    kpi_color = '#E53935' if ratio_gasto_ingreso > 80 else '#FF9800' if ratio_gasto_ingreso > 60 else '#00C853'
                    st.markdown(
                        f"""
                        <div class="metric-card" style="border-left: 4px solid {kpi_color};">
                            <div class="metric-label">Ratio Gasto/Ingreso</div>
                            <div class="metric-value" style="color: {kpi_color};">{ratio_gasto_ingreso:.1f}%</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with kpi_cols[1]:
                    kpi_color = '#00C853' if capacidad_ahorro > 20 else '#FF9800' if capacidad_ahorro > 10 else '#E53935'
                    st.markdown(
                        f"""
                        <div class="metric-card" style="border-left: 4px solid {kpi_color};">
                            <div class="metric-label">Capacidad Ahorro</div>
                            <div class="metric-value" style="color: {kpi_color};">{capacidad_ahorro:.1f}%</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with kpi_cols[2]:
                    kpi_color = '#E53935' if ratio_deuda > 40 else '#FF9800' if ratio_deuda > 25 else '#00C853'
                    st.markdown(
                        f"""
                        <div class="metric-card" style="border-left: 4px solid {kpi_color};">
                            <div class="metric-label">Ratio Deuda/Ingreso</div>
                            <div class="metric-value" style="color: {kpi_color};">{ratio_deuda:.1f}%</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with kpi_cols[3]:
                    kpi_color = '#00C853' if crecimiento_ingresos > 0 else '#E53935'
                    st.markdown(
                        f"""
                        <div class="metric-card" style="border-left: 4px solid {kpi_color};">
                            <div class="metric-label">Crecimiento Ingresos</div>
                            <div class="metric-value" style="color: {kpi_color};">{crecimiento_ingresos:+.1f}%</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with kpi_cols[4]:
                    kpi_color = '#00C853' if eficiencia_gastos > 60 else '#FF9800' if eficiencia_gastos > 40 else '#E53935'
                    st.markdown(
                        f"""
                        <div class="metric-card" style="border-left: 4px solid {kpi_color};">
                            <div class="metric-label">Eficiencia Gastos</div>
                            <div class="metric-value" style="color: {kpi_color};">{eficiencia_gastos:.1f}%</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                # Gráfico de KPIs
                kpi_data = pd.DataFrame({
                    'KPI': ['Gasto/Ingreso', 'Ahorro', 'Deuda/Ingreso', 'Eficiencia'],
                    'Valor': [ratio_gasto_ingreso, capacidad_ahorro, ratio_deuda, eficiencia_gastos],
                    'Meta': [60, 20, 30, 60]
                })
                
                fig_kpi = go.Figure()
                fig_kpi.add_trace(go.Bar(
                    name='Actual',
                    x=kpi_data['KPI'],
                    y=kpi_data['Valor'],
                    marker_color='rgba(0, 115, 230, 0.8)'
                ))
                fig_kpi.add_trace(go.Scatter(
                    name='Meta',
                    x=kpi_data['KPI'],
                    y=kpi_data['Meta'],
                    mode='markers+lines',
                    marker=dict(size=10, color='#00C853'),
                    line=dict(color='#00C853', dash='dash')
                ))
                fig_kpi.update_layout(
                    title='KPIs vs Metas',
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    title_font_color='white',
                    legend=dict(font_color='white')
                )
                st.plotly_chart(fig_kpi, use_container_width=True)
            else:
                st.info("Necesitas ingresos registrados para ver los KPIs")
            
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Alertas y recomendaciones en tiempo real
            st.markdown(
                '<div class="glass-card">',
                unsafe_allow_html=True
            )
            st.subheader("🚨 Alertas en Tiempo Real")
            st.markdown(
                """
                <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem; margin-bottom: 1rem;">
                    <strong>Monitoreo en Tiempo Real:</strong> Sistema de alertas que detecta problemas financieros 
                    y proporciona recomendaciones inmediatas para mejorar tu situación.
                </p>
                """,
                unsafe_allow_html=True
            )

            # Verificar que hay datos para analizar
            if user_data.get('movimientos') and len(user_data.get('movimientos', [])) > 0:
                alertas = []
                recomendaciones = []
                alertas_criticas = []

                # Análisis de capacidad de ahorro
                if ingresos_mensuales > 0:
                    ratio_gasto = (total_gastos / ingresos_mensuales) * 100 if ingresos_mensuales > 0 else 0
                    if ratio_gasto > 90:
                        alertas_criticas.append({
                            'tipo': 'Crítica',
                            'mensaje': f"⚠️ CRÍTICO: Tus gastos representan el {ratio_gasto:.1f}% de tus ingresos. Riesgo de insolvencia.",
                            'accion': 'Reducir gastos inmediatamente en al menos 20%'
                        })
                    elif ratio_gasto > 70:
                        alertas.append({
                            'tipo': 'Alta',
                            'mensaje': f"Tus gastos representan el {ratio_gasto:.1f}% de tus ingresos. Hay espacio para ahorrar más.",
                            'accion': 'Revisa gastos no esenciales'
                        })
                    elif flujo_neto > ingresos_mensuales * 0.2:
                        capacidad_ahorro = (flujo_neto / ingresos_mensuales * 100) if ingresos_mensuales > 0 else 0
                        recomendaciones.append({
                            'tipo': 'Éxito',
                            'mensaje': f"✅ Excelente! Estás ahorrando el {capacidad_ahorro:.1f}% de tus ingresos. ¡Sigue así!",
                            'accion': 'Considera aumentar tus inversiones'
                        })

                # Análisis de deudas
                deudas = user_data.get('deudas', [])
                if deudas:
                    pagos_deuda = sum(d.get('pago_mensual', 0) for d in deudas)
                    ratio_deuda = (pagos_deuda / ingresos_mensuales * 100) if ingresos_mensuales > 0 else 0
                    if ratio_deuda > 40:
                        alertas_criticas.append({
                            'tipo': 'Crítica',
                            'mensaje': f"⚠️ CRÍTICO: Tus pagos de deuda representan el {ratio_deuda:.1f}% de tus ingresos.",
                            'accion': 'Considera consolidar deudas o negociar plazos'
                        })
                    elif ratio_deuda > 25:
                        alertas.append({
                            'tipo': 'Alta',
                            'mensaje': f"Tus pagos de deuda representan el {ratio_deuda:.1f}% de tus ingresos.",
                            'accion': 'Prioriza pagar deudas con mayor tasa de interés'
                        })

                # Análisis de categorías
                if (df_mov['tipo'] == 'Gasto').any():
                    gastos = df_mov[df_mov['tipo'] == 'Gasto']
                    gastos_cat = gastos.groupby('categoria')['monto'].sum()
                    if not gastos_cat.empty:
                        cat_max = gastos_cat.idxmax()
                        porcentaje = (gastos_cat[cat_max] / total_gastos * 100) if total_gastos > 0 else 0
                        if porcentaje > 40:
                            alertas.append({
                                'tipo': 'Media',
                                'mensaje': f"{cat_max} representa el {porcentaje:.1f}% de tus gastos.",
                                'accion': 'Revisa si puedes optimizar esta categoría'
                            })

                # Usar análisis predictivo para alertas avanzadas
                try:
                    bi = BIAvanzado(user_data)
                    analisis_pred = bi.predecir_riesgo_endeudamiento(user_data)
                    if analisis_pred and analisis_pred.get('riesgo_actual') in ['Alto', 'Crítico']:
                        alertas_criticas.append({
                            'tipo': 'Predictiva',
                            'mensaje': f"🔮 PREDICCIÓN: Riesgo {analisis_pred.get('riesgo_actual')} detectado. Tendencia: {analisis_pred.get('tendencia_gastos', 0)*100:+.1f}%",
                            'accion': analisis_pred.get('recomendaciones', ['Revisa tus gastos'])[0] if analisis_pred.get('recomendaciones') else 'Revisa tus gastos'
                        })
                except:
                    pass

                # Mostrar alertas críticas primero (con onda roja)
                for alerta in alertas_criticas:
                    st.markdown(
                        f'<div class="alert-danger" style="border-left: 4px solid #E53935; padding: 1rem; margin: 0.5rem 0;">'
                        f'<div style="position: relative; z-index: 1;">'
                        f'<strong>{alerta["tipo"]}:</strong> {alerta["mensaje"]}<br>'
                        f'<small style="opacity: 0.8;">💡 Acción: {alerta["accion"]}</small>'
                        f'</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                
                # Mostrar alertas normales (con onda amarilla)
                for alerta in alertas:
                    st.markdown(
                        f'<div class="alert-warning" style="border-left: 4px solid #FF9800; padding: 1rem; margin: 0.5rem 0;">'
                        f'<div style="position: relative; z-index: 1;">'
                        f'<strong>{alerta["tipo"]}:</strong> {alerta["mensaje"]}<br>'
                        f'<small style="opacity: 0.8;">💡 Acción: {alerta["accion"]}</small>'
                        f'</div>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
                
                # Mostrar recomendaciones
                for rec in recomendaciones:
                    st.markdown(
                        f'<div class="alert-success" style="border-left: 4px solid #00C853; padding: 1rem; margin: 0.5rem 0;">'
                        f'<strong>{rec["tipo"]}:</strong> {rec["mensaje"]}<br>'
                        f'<small style="opacity: 0.8;">💡 Acción: {rec["accion"]}</small>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                if not alertas and not alertas_criticas and not recomendaciones:
                    st.markdown(
                        '<div class="alert-success">✅ Todo se ve bien. No hay alertas pendientes. Tu situación financiera es saludable.</div>',
                        unsafe_allow_html=True
                    )
            else:
                st.info("Agrega movimientos para ver las alertas y recomendaciones")

            st.markdown('</div>', unsafe_allow_html=True)
            
            # Secciones adicionales
            st.markdown("---")
            
            tabs = st.tabs(["Agregar Movimiento", "Agregar Deuda", "Agregar Meta", "Ver Todo"])

            with tabs[0]:
                with st.form("add_mov_form"):
                    tipo = st.radio("Tipo", ["Ingreso", "Gasto"], horizontal=True)
                    tipo_real = "Ingreso" if "Ingreso" in tipo else "Gasto"
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        fecha = st.date_input("Fecha", value=date.today(), key="add_fecha")
                    with col2:
                        categoria = st.selectbox("Categoría", list(CATEGORY_MAP.keys()), format_func=lambda x: f"{CATEGORY_ICONS[x]} {x}", key="add_cat")
                    
                    descripcion = st.text_input("Descripción", key="add_desc")
                    monto = st.number_input("Monto", min_value=0.01, value=100.0, step=50.0, format="%.2f", key="add_monto")
                    
                    if st.form_submit_button("Guardar", use_container_width=True):
                        nuevo_mov = {
                            'fecha': fecha.strftime('%Y-%m-%d'),
                            'tipo': tipo_real,
                            'categoria': categoria,
                            'descripcion': descripcion,
                            'monto': float(monto)
                        }
                        if 'movimientos' not in user_data:
                            user_data['movimientos'] = []
                        user_data['movimientos'].append(nuevo_mov)
                        save_user_data(user_email, user_data)
                        st.session_state.user_data = user_data
                        st.success("Movimiento guardado")
                        st.rerun()

            with tabs[1]:
                with st.form("deuda_form"):
                    st.markdown("### Registrar Deuda o Compromiso")
                    tipo = st.selectbox("Tipo", ["Tarjeta de Crédito", "Préstamo Personal", "Hipoteca", "Educación", "Otro"])
                    saldo = st.number_input("Saldo actual", min_value=0.01, value=5000.0, step=100.0, format="%.2f")
                    pago_mensual = st.number_input("Pago mensual", min_value=0.01, value=500.0, step=50.0, format="%.2f")
                    tasa = st.slider("Tasa de interés anual (%)", min_value=0, max_value=100, value=30)
                    
                    if st.form_submit_button("Guardar Deuda", use_container_width=True):
                        nueva_deuda = {
                            'tipo': tipo,
                            'saldo': float(saldo),
                            'pago_mensual': float(pago_mensual),
                            'tasa': tasa,
                            'fecha': datetime.now().strftime('%Y-%m-%d')
                        }
                        if 'deudas' not in user_data:
                            user_data['deudas'] = []
                        user_data['deudas'].append(nueva_deuda)
                        save_user_data(user_email, user_data)
                        st.session_state.user_data = user_data
                        st.success("Deuda registrada")
                        st.rerun()

            with tabs[2]:
                with st.form("meta_form"):
                    st.markdown("### Definir Meta de Ahorro")
                    objetivo = st.text_input("¿Qué quieres lograr?", placeholder="Ej: Fondo de emergencia")
                    monto = st.number_input("Monto objetivo", min_value=0.01, value=20000.0, step=500.0, format="%.2f")
                    plazo = st.slider("Plazo (meses)", min_value=1, max_value=60, value=12)
                    
                    if st.form_submit_button("Guardar Meta", use_container_width=True):
                        aporte_mensual = round(monto / plazo, 2)
                        nueva_meta = {
                            'objetivo': objetivo,
                            'monto': float(monto),
                            'plazo': plazo,
                            'aportar': aporte_mensual,
                            'fecha': datetime.now().strftime('%Y-%m-%d')
                        }
                        if 'metas' not in user_data:
                            user_data['metas'] = []
                        user_data['metas'].append(nueva_meta)
                        save_user_data(user_email, user_data)
                        st.session_state.user_data = user_data
                        st.success(f"Meta guardada. Necesitas ahorrar ${aporte_mensual:,.2f} al mes.")
                        st.rerun()

            with tabs[3]:
                st.markdown("### Resumen Completo")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### Movimientos")
                    if user_data.get('movimientos'):
                        df = pd.DataFrame(user_data['movimientos'])
                        st.dataframe(df, use_container_width=True, hide_index=True)
                    else:
                        st.info("No hay movimientos registrados")
                
                with col2:
                    st.markdown("#### Deudas")
                    if user_data.get('deudas'):
                        df_deudas = pd.DataFrame(user_data['deudas'])
                        st.dataframe(df_deudas, use_container_width=True, hide_index=True)
                    else:
                        st.info("No hay deudas registradas")
                
                st.markdown("#### Metas")
                if user_data.get('metas'):
                    df_metas = pd.DataFrame(user_data['metas'])
                    st.dataframe(df_metas, use_container_width=True, hide_index=True)
                else:
                    st.info("No hay metas registradas")
        
        # Nuevas secciones del sistema BI
        elif page == "Método de Sueldo":
            st.markdown(
                """
                <div class="glass-container">
                    <h2 style="color: white; text-align: center; margin-bottom: 1rem;">Método de Sueldo</h2>
                    <p style="color: rgba(255,255,255,0.9); text-align: center;">
                        Distribuye tu sueldo de manera inteligente. Te ayudamos a organizar tus gastos según la regla 50/30/20.
                    </p>
                    <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>Beneficio:</strong> Optimiza tu presupuesto asignando el 50% a necesidades, 30% a deseos y 20% a ahorro. 
                        Esto te ayuda a mantener control financiero y alcanzar tus metas de ahorro.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            distribucion = metodo_sueldo(user_data)
            
            if distribucion.get('distribucion'):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    st.subheader("Distribución Recomendada")
                    for categoria, monto in distribucion['distribucion'].items():
                        porcentaje = categoria.split('(')[1].split(')')[0]
                        st.metric(categoria, f"${monto:,.2f}")
                    st.markdown('</div>', unsafe_allow_html=True)
                
                with col2:
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    st.subheader("Tu Distribución Actual")
                    for categoria, monto in distribucion['gastos_actuales'].items():
                        st.metric(categoria, f"${monto:,.2f}")
                    st.markdown('</div>', unsafe_allow_html=True)
                
                if distribucion.get('recomendaciones'):
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    st.subheader("Recomendaciones")
                    for rec in distribucion['recomendaciones']:
                        st.warning(rec)
                    st.markdown('</div>', unsafe_allow_html=True)
        
        elif page == "Previsión de Deudas":
            st.markdown(
                """
                <div class="glass-container">
                    <h2 style="color: white; text-align: center; margin-bottom: 1rem;">Previsión de Deudas</h2>
                    <p style="color: rgba(255,255,255,0.9); text-align: center;">
                        Visualiza cómo se reducirán tus deudas mes a mes con tus pagos actuales.
                    </p>
                    <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>Beneficio:</strong> Conoce cuánto tiempo tomará pagar cada deuda y planifica mejor tus finanzas. 
                        Te ayuda a priorizar pagos y tomar decisiones informadas sobre refinanciamiento.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            proyeccion = predecir_deudas(user_data)
            
            if proyeccion.get('proyeccion_meses'):
                for deuda_proy in proyeccion['proyeccion_meses']:
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    st.subheader(f"Proyección: {deuda_proy['tipo']}")
                    if deuda_proy['proyeccion']:
                        df_proy = pd.DataFrame(deuda_proy['proyeccion'])
                        st.dataframe(df_proy, use_container_width=True, hide_index=True)
                    st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("Registra deudas para ver la proyección")
        
        elif page == "Recomendaciones":
            st.markdown(
                """
                <div class="glass-container">
                    <h2 style="color: white; text-align: center; margin-bottom: 1rem;">Recomendaciones de Inversión</h2>
                    <p style="color: rgba(255,255,255,0.9); text-align: center;">
                        Obtén recomendaciones personalizadas de inversión basadas en tu perfil y capacidad de ahorro.
                    </p>
                    <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>Beneficio:</strong> Maximiza tus rendimientos invirtiendo según tu perfil de riesgo. 
                        Las recomendaciones se adaptan a si eres conservador, moderado o agresivo, ayudándote a hacer crecer tu dinero de forma inteligente.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            recomendaciones = recomendar_inversiones(user_data)
            
            if recomendaciones:
                for rec in recomendaciones:
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    st.subheader(rec['tipo'])
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Monto Sugerido", f"${rec['monto_sugerido']:,.2f}")
                    with col2:
                        st.metric("Rendimiento Esperado", f"{rec['rendimiento_esperado']}%")
                    with col3:
                        st.metric("Riesgo", rec['riesgo'])
                    st.info(f"Razón: {rec['razon']}")
                    st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("Necesitas registrar movimientos para recibir recomendaciones personalizadas")
            
            # Alertas de sobreendeudamiento
            st.markdown("---")
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            st.subheader("Análisis de Sobreendeudamiento")
            st.markdown(
                """
                <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem; margin-bottom: 1rem;">
                    <strong>¿En qué te ayuda?</strong> Detecta si tus deudas están afectando tu capacidad financiera. 
                    Te alerta cuando tus compromisos superan niveles saludables, permitiéndote tomar acción antes de que sea un problema mayor.
                </p>
                """,
                unsafe_allow_html=True
            )
            
            sobreendeudamiento = calcular_sobreendeudamiento(user_data)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                nivel_color = {
                    'Saludable': '#00C853',
                    'Atención': '#FF9800',
                    'Moderado': '#FFC107',
                    'Alto': '#FF5722',
                    'Crítico': '#E53935',
                    'Sin datos': '#9E9E9E'
                }.get(sobreendeudamiento['nivel'], '#9E9E9E')
                st.metric("Nivel", sobreendeudamiento['nivel'])
            with col2:
                st.metric("Ratio Deuda/Ingreso", f"{sobreendeudamiento['ratio_deuda']}%")
            with col3:
                st.metric("Ratio Total", f"{sobreendeudamiento['ratio_total']}%")
            
            if sobreendeudamiento.get('alertas'):
                for alerta in sobreendeudamiento['alertas']:
                    st.error(alerta)
            else:
                st.success("Tu nivel de endeudamiento está dentro de parámetros saludables")
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        elif page == "Flujo Financiero":
            st.markdown(
                """
                <div class="glass-container">
                    <h2 style="color: white; text-align: center; margin-bottom: 1rem;">Predicción de Flujo Financiero</h2>
                    <p style="color: rgba(255,255,255,0.9); text-align: center;">
                        Proyecta tu situación financiera futura basada en tu historial y patrones de gasto.
                    </p>
                    <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>Beneficio:</strong> Anticipa tu flujo de efectivo para los próximos meses. 
                        Te ayuda a planificar gastos grandes, identificar meses con mayor liquidez y tomar decisiones financieras con anticipación.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            meses_proyeccion = st.slider("Meses a proyectar", min_value=3, max_value=12, value=6)
            proyeccion_flujo = predecir_flujo_financiero(user_data, meses_proyeccion)
            
            if not proyeccion_flujo.empty:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.dataframe(proyeccion_flujo, use_container_width=True, hide_index=True)
                
                # Gráfico
                fig = px.line(
                    proyeccion_flujo,
                    x='Mes',
                    y='Saldo Acumulado',
                    markers=True,
                    title='Proyección de Saldo Acumulado'
                )
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='white',
                    title_font_color='white'
                )
                st.plotly_chart(fig, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("Necesitas registrar movimientos para generar la proyección")
        
        elif page == "BI Avanzado":
            st.markdown(
                """
                <div class="glass-container">
                    <h2 style="color: white; text-align: center; margin-bottom: 1rem;">BI Avanzado</h2>
                    <p style="color: rgba(255,255,255,0.9); text-align: center;">
                        Análisis predictivo, PCA, Minería de Datos y OLAP multidimensional
                    </p>
                    <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>Beneficio:</strong> Utiliza técnicas avanzadas de Business Intelligence para análisis profundo. 
                        Incluye reducción de dimensionalidad (PCA), clustering, análisis predictivo y consultas OLAP para insights más precisos.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Inicializar BI Avanzado
            if user_data.get('movimientos'):
                bi = BIAvanzado(user_data)
                analisis = bi.analisis_completo()
                
                if 'error' not in analisis:
                    tabs_bi = st.tabs([
                        "Análisis Predictivo", 
                        "PCA - Reducción Dimensional", 
                        "Minería de Datos", 
                        "Cubos OLAP",
                        "ETL y Calidad"
                    ])
                    
                    # Tab 1: Análisis Predictivo
                    with tabs_bi[0]:
                        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                        st.subheader("Predicción de Riesgo de Endeudamiento")
                        
                        if analisis.get('analisis_predictivo'):
                            riesgo = analisis['analisis_predictivo']
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                riesgo_color = {
                                    'Bajo': '#00C853',
                                    'Moderado': '#FFC107',
                                    'Alto': '#FF9800',
                                    'Crítico': '#E53935'
                                }.get(riesgo.get('riesgo_actual', 'Moderado'), '#9E9E9E')
                                st.metric("Riesgo Actual", riesgo.get('riesgo_actual', 'N/A'))
                            with col2:
                                st.metric("Riesgo Futuro (3 meses)", riesgo.get('riesgo_futuro_3meses', 'N/A'))
                            with col3:
                                st.metric("Probabilidad", f"{riesgo.get('probabilidad', 0)*100:.1f}%")
                            
                            # Gráfico de ratios
                            ratios_data = {
                                'Ratio': ['Gasto/Ingreso', 'Deuda/Ingreso', 'Total'],
                                'Valor': [
                                    riesgo.get('ratio_gasto', 0),
                                    riesgo.get('ratio_deuda', 0),
                                    riesgo.get('ratio_total', 0)
                                ]
                            }
                            fig_ratios = px.bar(
                                pd.DataFrame(ratios_data),
                                x='Ratio',
                                y='Valor',
                                color='Valor',
                                color_continuous_scale='RdYlGn',
                                title='Análisis de Ratios Financieros'
                            )
                            fig_ratios.update_layout(
                                paper_bgcolor='rgba(0,0,0,0)',
                                plot_bgcolor='rgba(0,0,0,0)',
                                font_color='white',
                                title_font_color='white'
                            )
                            st.plotly_chart(fig_ratios, use_container_width=True)
                            
                            # Recomendaciones
                            if riesgo.get('recomendaciones'):
                                st.markdown("### Recomendaciones Predictivas")
                                for rec in riesgo['recomendaciones']:
                                    st.info(rec)
                        
                        st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Tab 2: PCA
                    with tabs_bi[1]:
                        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                        st.subheader("Reducción de Dimensionalidad (PCA)")
                        st.markdown(
                            """
                            <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem; margin-bottom: 1rem;">
                                <strong>¿En qué te ayuda?</strong> PCA reduce la complejidad de tus datos manteniendo la información más importante. 
                                Esto mejora la precisión del análisis al eliminar ruido y redundancias, permitiendo identificar patrones más claros.
                            </p>
                            """,
                            unsafe_allow_html=True
                        )
                        
                        if analisis.get('pca'):
                            pca_info = analisis['pca']
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("Varianza Total Explicada", f"{pca_info.get('varianza_total', 0)*100:.1f}%")
                                st.metric("Componentes Principales", pca_info.get('componentes_principales', 0))
                            with col2:
                                st.metric("Reducción", pca_info.get('reduccion_dimensiones', 'N/A'))
                            
                            # Gráfico de varianza explicada
                            if pca_info.get('varianza_explicada'):
                                var_df = pd.DataFrame({
                                    'Componente': [f'PC{i+1}' for i in range(len(pca_info['varianza_explicada']))],
                                    'Varianza': pca_info['varianza_explicada']
                                })
                                fig_pca = px.bar(
                                    var_df,
                                    x='Componente',
                                    y='Varianza',
                                    title='Varianza Explicada por Componente Principal',
                                    color='Varianza',
                                    color_continuous_scale='Blues'
                                )
                                fig_pca.update_layout(
                                    paper_bgcolor='rgba(0,0,0,0)',
                                    plot_bgcolor='rgba(0,0,0,0)',
                                    font_color='white',
                                    title_font_color='white'
                                )
                                st.plotly_chart(fig_pca, use_container_width=True)
                        else:
                            st.info("Se necesitan más datos para aplicar PCA (mínimo 3 registros)")
                        
                        st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Tab 3: Minería de Datos
                    with tabs_bi[2]:
                        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                        st.subheader("Minería de Datos - Patrones y Clustering")
                        st.markdown(
                            """
                            <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem; margin-bottom: 1rem;">
                                <strong>¿En qué te ayuda?</strong> Identifica patrones ocultos en tus gastos mediante clustering y clasificación. 
                                Descubre grupos de gastos similares y detecta comportamientos atípicos para optimizar tu presupuesto.
                            </p>
                            """,
                            unsafe_allow_html=True
                        )
                        
                        mineria = analisis.get('mineria_datos', {})
                        
                        # Clustering
                        if mineria.get('clustering'):
                            st.markdown("#### Clustering de Gastos")
                            clustering = mineria['clustering']
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("Score de Silueta", f"{clustering.get('silhouette_score', 0):.3f}")
                            with col2:
                                st.metric("Total de Gastos", clustering.get('total_gastos', 0))
                            
                            # Mostrar clusters
                            if clustering.get('clusters'):
                                for cluster_name, cluster_data in clustering['clusters'].items():
                                    with st.expander(f"{cluster_name} - ${cluster_data.get('monto_promedio', 0):,.2f} promedio"):
                                        st.write(f"Cantidad: {cluster_data.get('cantidad', 0)}")
                                        st.write(f"Monto total: ${cluster_data.get('monto_total', 0):,.2f}")
                                        if cluster_data.get('categorias_frecuentes'):
                                            st.write("Categorías frecuentes:")
                                            for cat, count in cluster_data['categorias_frecuentes'].items():
                                                st.write(f"  - {cat}: {count}")
                        
                        # Patrones de gasto
                        if mineria.get('patrones_gasto'):
                            st.markdown("#### Clasificación de Patrones")
                            patrones = mineria['patrones_gasto']
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Gastos Atípicos (Altos)", patrones.get('gastos_atipicos', 0))
                            with col2:
                                st.metric("Gastos Normales", patrones.get('gastos_normales', 0))
                            with col3:
                                st.metric("Gastos Bajos", patrones.get('gastos_bajos', 0))
                            
                            if patrones.get('patrones'):
                                fig_patrones = px.pie(
                                    values=list(patrones['patrones'].values()),
                                    names=list(patrones['patrones'].keys()),
                                    title='Distribución de Patrones de Gasto'
                                )
                                fig_patrones.update_layout(
                                    paper_bgcolor='rgba(0,0,0,0)',
                                    plot_bgcolor='rgba(0,0,0,0)',
                                    font_color='white',
                                    title_font_color='white'
                                )
                                st.plotly_chart(fig_patrones, use_container_width=True)
                        
                        # Regresión
                        if mineria.get('regresion_flujo'):
                            st.markdown("#### Predicción de Flujo con ML")
                            regresion = mineria['regresion_flujo']
                            
                            if regresion.get('predicciones'):
                                pred_df = pd.DataFrame(regresion['predicciones'])
                                st.dataframe(pred_df, use_container_width=True, hide_index=True)
                                
                                # Gráfico de predicciones
                                fig_pred = px.line(
                                    pred_df,
                                    x='mes',
                                    y='flujo_predicho',
                                    markers=True,
                                    title='Predicción de Flujo Financiero (Random Forest)',
                                    labels={'flujo_predicho': 'Flujo Predicho', 'mes': 'Mes Futuro'}
                                )
                                fig_pred.update_layout(
                                    paper_bgcolor='rgba(0,0,0,0)',
                                    plot_bgcolor='rgba(0,0,0,0)',
                                    font_color='white',
                                    title_font_color='white'
                                )
                                st.plotly_chart(fig_pred, use_container_width=True)
                            
                            if regresion.get('metricas'):
                                st.markdown("##### Métricas del Modelo")
                                metricas = regresion['metricas']
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.metric("R² Score", f"{metricas.get('r2_score', 0):.3f}")
                                with col2:
                                    st.metric("MSE", f"{metricas.get('mse', 0):.2f}")
                        
                        st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Tab 4: OLAP
                    with tabs_bi[3]:
                        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                        st.subheader("Cubos OLAP - Análisis Multidimensional")
                        st.markdown(
                            """
                            <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem; margin-bottom: 1rem;">
                                <strong>¿En qué te ayuda?</strong> Los cubos OLAP permiten analizar tus datos desde múltiples perspectivas (tiempo, categoría, tipo). 
                                Puedes hacer drill-down para ver detalles o roll-up para ver resúmenes, facilitando análisis interactivos y profundos.
                            </p>
                            """,
                            unsafe_allow_html=True
                        )
                        
                        if analisis.get('etl', {}).get('cubo_olap'):
                            cubo_info = analisis['etl']['cubo_olap']
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("Hechos (Transacciones)", cubo_info.get('hechos', 0))
                            with col2:
                                st.metric("Dimensiones", cubo_info.get('dimensiones', 0))
                        
                        if analisis.get('olap'):
                            olap_data = analisis['olap']
                            
                            # Consulta por tiempo
                            if olap_data.get('por_tiempo'):
                                st.markdown("##### Análisis por Tiempo (Roll-up)")
                                df_tiempo = pd.DataFrame(olap_data['por_tiempo'])
                                st.dataframe(df_tiempo, use_container_width=True, hide_index=True)
                                
                                if 'monto_total' in df_tiempo.columns:
                                    fig_tiempo = px.bar(
                                        df_tiempo,
                                        x='tiempo',
                                        y='monto_total',
                                        title='Flujo por Período Temporal',
                                        color='monto_total',
                                        color_continuous_scale='RdYlGn'
                                    )
                                    fig_tiempo.update_layout(
                                        paper_bgcolor='rgba(0,0,0,0)',
                                        plot_bgcolor='rgba(0,0,0,0)',
                                        font_color='white',
                                        title_font_color='white'
                                    )
                                    st.plotly_chart(fig_tiempo, use_container_width=True)
                            
                            # Consulta por categoría
                            if olap_data.get('por_categoria'):
                                st.markdown("##### Análisis por Categoría (Drill-down)")
                                df_cat = pd.DataFrame(olap_data['por_categoria'])
                                st.dataframe(df_cat, use_container_width=True, hide_index=True)
                                
                                if 'monto_total' in df_cat.columns:
                                    fig_cat = px.treemap(
                                        df_cat,
                                        path=['categoria'],
                                        values='monto_total',
                                        title='Distribución Multidimensional por Categoría'
                                    )
                                    fig_cat.update_layout(
                                        paper_bgcolor='rgba(0,0,0,0)',
                                        plot_bgcolor='rgba(0,0,0,0)',
                                        font_color='white',
                                        title_font_color='white'
                                    )
                                    st.plotly_chart(fig_cat, use_container_width=True)
                        
                        st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Tab 5: ETL y Calidad
                    with tabs_bi[4]:
                        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                        st.subheader("ETL Optimizado y Calidad de Datos")
                        st.markdown(
                            """
                            <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem; margin-bottom: 1rem;">
                                <strong>¿En qué te ayuda?</strong> El proceso ETL (Extract, Transform, Load) asegura que tus datos estén limpios, 
                                validados y listos para análisis. La calidad de datos garantiza confiabilidad en las decisiones basadas en información precisa.
                            </p>
                            """,
                            unsafe_allow_html=True
                        )
                        
                        if analisis.get('etl'):
                            etl_info = analisis['etl']
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("Registros Procesados", etl_info.get('registros_procesados', 0))
                            
                            if etl_info.get('calidad_datos'):
                                calidad = etl_info['calidad_datos']
                                st.markdown("##### Métricas de Calidad")
                                
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.metric("Completitud", f"{calidad.get('completitud', 0)*100:.1f}%")
                                with col2:
                                    st.metric("Registros Válidos", calidad.get('registros_validos', 0))
                                with col3:
                                    st.metric("Duplicados", calidad.get('duplicados', 0))
                                with col4:
                                    st.metric("Total", calidad.get('total_registros', 0))
                                
                                # Gráfico de calidad
                                calidad_df = pd.DataFrame({
                                    'Métrica': ['Completitud', 'Válidos', 'Duplicados'],
                                    'Valor': [
                                        calidad.get('completitud', 0) * 100,
                                        calidad.get('registros_validos', 0),
                                        calidad.get('duplicados', 0)
                                    ]
                                })
                                fig_calidad = px.bar(
                                    calidad_df,
                                    x='Métrica',
                                    y='Valor',
                                    title='Calidad de Datos',
                                    color='Valor',
                                    color_continuous_scale='RdYlGn'
                                )
                                fig_calidad.update_layout(
                                    paper_bgcolor='rgba(0,0,0,0)',
                                    plot_bgcolor='rgba(0,0,0,0)',
                                    font_color='white',
                                    title_font_color='white'
                                )
                                st.plotly_chart(fig_calidad, use_container_width=True)
                        
                        st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.error(analisis.get('error', 'Error en el análisis'))
            else:
                st.info("Registra movimientos para acceder al análisis BI avanzado")
        
        elif page == "Reportes":
            st.markdown(
                """
                <div class="glass-container">
                    <h2 style="color: white; text-align: center; margin-bottom: 1rem;">Generar Reportes</h2>
                    <p style="color: rgba(255,255,255,0.9); text-align: center;">
                        Exporta tu información financiera en formato PDF o CSV para análisis externo o respaldo.
                    </p>
                    <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>Beneficio:</strong> Mantén un registro profesional de tus finanzas. 
                        Los reportes incluyen resúmenes, análisis y proyecciones que puedes compartir con asesores financieros o usar para planificación tributaria.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.subheader("Reporte PDF")
                st.markdown(
                    """
                    <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem;">
                        Genera un reporte completo en PDF con gráficos, análisis y resúmenes financieros.
                    </p>
                    """,
                    unsafe_allow_html=True
                )
                if st.button("Generar Reporte PDF", use_container_width=True):
                    try:
                        filename = generar_reporte_pdf(user_data, user_email)
                        with open(filename, "rb") as pdf_file:
                            st.download_button(
                                label="Descargar PDF",
                                data=pdf_file.read(),
                                file_name=filename,
                                mime="application/pdf",
                                use_container_width=True
                            )
                        st.success(f"Reporte PDF generado: {filename}")
                    except Exception as e:
                        st.error(f"Error al generar PDF: {str(e)}")
                st.markdown('</div>', unsafe_allow_html=True)
            
            with col2:
                st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                st.subheader("Reporte CSV")
                st.markdown(
                    """
                    <p style="color: rgba(255,255,255,0.8); font-size: 0.9rem;">
                        Exporta tus datos en formato CSV para análisis en Excel u otras herramientas.
                    </p>
                    """,
                    unsafe_allow_html=True
                )
                if st.button("Generar Reporte CSV", use_container_width=True):
                    try:
                        filename = generar_reporte_csv(user_data, user_email)
                        with open(filename, "rb") as csv_file:
                            st.download_button(
                                label="Descargar CSV",
                                data=csv_file.read(),
                                file_name=filename,
                                mime="text/csv",
                                use_container_width=True
                            )
                        st.success(f"Reporte CSV generado: {filename}")
                    except Exception as e:
                        st.error(f"Error al generar CSV: {str(e)}")
                st.markdown('</div>', unsafe_allow_html=True)
        
        elif page == "Movimientos":
            st.markdown(
                """
                <div class="glass-container">
                    <h2 style="color: white; text-align: center; margin-bottom: 1rem;">Registrar Movimientos</h2>
                    <p style="color: rgba(255,255,255,0.9); text-align: center;">
                        Clasificación de gastos por palabras clave. El sistema sugiere la categoría basándose en la descripción.
                    </p>
                    <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>Beneficio:</strong> Ahorra tiempo al registrar gastos. El sistema sugiere la categoría de tus transacciones, 
                        ayudándote a mantener un registro organizado sin esfuerzo adicional.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            with st.form("movimiento_auto_form"):
                tipo = st.radio("Tipo", ["Ingreso", "Gasto"], horizontal=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    fecha = st.date_input("Fecha", value=date.today())
                with col2:
                    descripcion = st.text_input("Descripción", placeholder="Ej: Pago de servicios, Supermercado, etc.")
                
                monto = st.number_input("Monto", min_value=0.01, value=100.0, step=50.0, format="%.2f")
                
                # Clasificación por palabras clave
                categoria_sugerida = "Otros"
                if descripcion and tipo == "Gasto":
                    categoria_sugerida = clasificar_gasto_automatico(descripcion, monto)
                
                categoria = st.selectbox(
                    "Categoría",
                    list(CATEGORY_MAP.keys()),
                    index=list(CATEGORY_MAP.keys()).index(categoria_sugerida) if categoria_sugerida in CATEGORY_MAP else 0,
                    help="Categoría sugerida basada en palabras clave de la descripción"
                )
                
                if st.form_submit_button("Guardar Movimiento", use_container_width=True):
                    nuevo_mov = {
                        'fecha': fecha.strftime('%Y-%m-%d'),
                        'tipo': tipo,
                        'categoria': categoria,
                        'descripcion': descripcion,
                        'monto': float(monto)
                    }
                    if 'movimientos' not in user_data:
                        user_data['movimientos'] = []
                    user_data['movimientos'].append(nuevo_mov)
                    save_user_data(user_email, user_data)
                    st.session_state.user_data = user_data
                    st.success("Movimiento guardado correctamente")
                    st.rerun()
        
        elif page == "Deudas":
            st.markdown(
                """
                <div class="glass-container">
                    <h2 style="color: white; text-align: center; margin-bottom: 1rem;">Registrar Deudas</h2>
                    <p style="color: rgba(255,255,255,0.9); text-align: center;">
                        Registra tus compromisos financieros para análisis y seguimiento.
                    </p>
                    <p style="color: rgba(255,255,255,0.7); text-align: center; font-size: 0.9rem; margin-top: 0.5rem;">
                        <strong>Beneficio:</strong> Mantén un registro completo de todas tus deudas. 
                        El sistema calcula ratios de endeudamiento y alerta cuando superas niveles saludables.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            with st.form("deuda_form_bi"):
                tipo = st.selectbox("Tipo", ["Tarjeta de Crédito", "Préstamo Personal", "Hipoteca", "Educación", "Otro"])
                saldo = st.number_input("Saldo actual", min_value=0.01, value=5000.0, step=100.0, format="%.2f")
                pago_mensual = st.number_input("Pago mensual", min_value=0.01, value=500.0, step=50.0, format="%.2f")
                tasa = st.slider("Tasa de interés anual (%)", min_value=0, max_value=100, value=30)
                
                if st.form_submit_button("Guardar Deuda", use_container_width=True):
                    nueva_deuda = {
                        'tipo': tipo,
                        'saldo': float(saldo),
                        'pago_mensual': float(pago_mensual),
                        'tasa': tasa,
                        'fecha': datetime.now().strftime('%Y-%m-%d')
                    }
                    if 'deudas' not in user_data:
                        user_data['deudas'] = []
                    user_data['deudas'].append(nueva_deuda)
                    save_user_data(user_email, user_data)
                    st.session_state.user_data = user_data
                    st.success("Deuda registrada. Revisa la sección 'Previsión de Deudas' para ver proyecciones.")
                    st.rerun()

