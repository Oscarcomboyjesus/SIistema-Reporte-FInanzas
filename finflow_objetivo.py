#!/usr/bin/env python3
"""
FinFlow Objetivo – Sistema BI Financiero Intuitivo
• Clasificación automática de gastos
• Gestión de compromisos/deudas
• Proyección de flujo y simulación de saldo futuro
• Persistencia en archivo JSON
• Interfaz con fondo dinámico
"""

import json
from pathlib import Path
from datetime import datetime, date

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------------------------------------------------
# Configuración inicial y estilos
# -----------------------------------------------------------------------------
# Nota para programadores/diseñadores:
# set_page_config se ejecuta antes de renderizar cualquier componente Streamlit.
# Cambiar layout o iconos aquí impacta en la UX inicial y en el comportamiento responsive.
st.set_page_config(
    page_title="FinFlow Objetivo",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700&display=swap');

    :root {
        --bg: #f5f7fb;
        --panel: rgba(255,255,255,0.94);
        --primary: #2563eb;
        --secondary: #0ea5e9;
        --text: #0f172a;
        --muted: #64748b;
        --border: #e2e8f0;
        --positive: #16a34a;
        --negative: #dc2626;
    }

    body {
        background: linear-gradient(160deg, #f5f7fb 0%, #e0ecff 45%, #f8fbff 100%) !important;
        color: var(--text);
        font-family: 'Manrope', sans-serif;
    }

    .stApp {
        color: var(--text);
        font-family: 'Manrope', sans-serif;
        background: transparent;
    }

    .hero {
        background: var(--panel);
        padding: 2.8rem;
        border-radius: 24px;
        border: 1px solid rgba(226,232,240,0.8);
        box-shadow: 0 24px 60px -35px rgba(14, 116, 210, 0.45);
        margin-bottom: 1.75rem;
    }

    .hero h1 {
        margin: 0;
        font-size: 2.8rem;
        font-weight: 700;
    }

    .hero p {
        margin-top: 0.75rem;
        color: var(--muted);
        font-size: 1.05rem;
        max-width: 760px;
    }

    .step-flow {
        display: flex;
        gap: 0.6rem;
        flex-wrap: wrap;
        margin-top: 1.2rem;
    }

    .step-chip {
        padding: 0.55rem 1.2rem;
        border-radius: 999px;
        background: rgba(37, 99, 235, 0.12);
        color: var(--primary);
        font-weight: 600;
        font-size: 0.95rem;
        border: 1px solid rgba(37, 99, 235, 0.25);
    }

    .panel {
        background: var(--panel);
        border-radius: 20px;
        padding: 2rem;
        border: 1px solid rgba(226,232,240,0.8);
        margin-bottom: 1.5rem;
        box-shadow: 0 18px 40px -28px rgba(15, 23, 42, 0.35);
    }

    .metric-card {
        background: linear-gradient(135deg, rgba(37, 99, 235, 0.18), rgba(14, 165, 233, 0.08));
        padding: 1.6rem;
        border-radius: 18px;
        border: 1px solid rgba(226,232,240,0.65);
    }

    .metric-card h4 {
        margin: 0;
        text-transform: uppercase;
        color: var(--muted);
        letter-spacing: 0.05em;
        font-size: 0.82rem;
    }

    .metric-card h2 {
        margin: 0.45rem 0 0;
        font-size: 2.4rem;
        font-weight: 700;
    }

    .success-box {
        background: rgba(22, 163, 74, 0.12);
        border: 1px solid rgba(22, 163, 74, 0.25);
        border-radius: 12px;
        padding: 1rem;
        font-weight: 500;
        color: var(--positive);
    }

    .alert-box {
        background: rgba(220, 38, 38, 0.1);
        border: 1px solid rgba(220, 38, 38, 0.25);
        border-radius: 12px;
        padding: 1rem;
        color: var(--negative);
        margin-bottom: 0.85rem;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
        border: 1px solid rgba(226,232,240,0.8);
        background: rgba(255,255,255,0.85);
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        color: var(--muted);
    }

    .stTabs [aria-selected="true"] {
        border-color: rgba(37, 99, 235, 0.55);
        color: var(--primary);
        background: rgba(37, 99, 235, 0.16);
        box-shadow: 0 14px 32px -24px rgba(37, 99, 235, 1);
    }

    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, var(--primary), var(--secondary));
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.9rem;
        font-weight: 600;
        font-size: 1rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 18px 35px -20px rgba(37, 99, 235, 0.7);
    }
</style>
    """,
    unsafe_allow_html=True
)

# -----------------------------------------------------------------------------
# Persistencia en disco
# -----------------------------------------------------------------------------
# Guardamos la data en JSON local para mantener la sesión entre ejecuciones.
# Si en el futuro se integra una base remota, sustituir Path por un cliente externo.
DATA_PATH = Path(__file__).with_name("finflow_objetivo.json")


def load_data() -> dict:
    if DATA_PATH.exists():
        try:
            with DATA_PATH.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {'usuarios': [], 'movimientos': [], 'deudas': [], 'metas': []}
    return {'usuarios': [], 'movimientos': [], 'deudas': [], 'metas': []}


def save_data(payload: dict) -> None:
    with DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


# -----------------------------------------------------------------------------
# Cargar datos persistidos en session_state
# -----------------------------------------------------------------------------
# Streamlit recarga el script completo en cada interacción;
# por eso usamos session_state para no perder información ya capturada.
if 'financial_data' not in st.session_state:
    st.session_state.financial_data = load_data()


data = st.session_state.financial_data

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

# -----------------------------------------------------------------------------
# Utilidades
# -----------------------------------------------------------------------------
def transactions_df() -> pd.DataFrame:
    if not data['movimientos']:
        return pd.DataFrame()
    df = pd.DataFrame(data['movimientos'])
    df['fecha_dt'] = pd.to_datetime(df['fecha'])
    df['clasificacion'] = df['categoria'].map(CATEGORY_MAP)
    df['icono'] = df['categoria'].map(CATEGORY_ICONS)
    df['monto_signed'] = df.apply(lambda row: row['monto'] if row['tipo'] == 'Ingreso' else -row['monto'], axis=1)
    return df


def forecast_cash_flow(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    df_monthly = df.resample('MS', on='fecha_dt').agg({'monto_signed': 'sum'}).rename(columns={'monto_signed': 'neto'})
    df_monthly = df_monthly[df_monthly.index < df_monthly.index.max() + pd.offsets.MonthBegin(1)]
    if len(df_monthly) < 3:
        return pd.DataFrame()
    df_monthly.reset_index(inplace=True)
    df_monthly['index'] = np.arange(len(df_monthly))
    slope, intercept = np.polyfit(df_monthly['index'], df_monthly['neto'], deg=1)
    future = []
    last_index = df_monthly['index'].max()
    last_period = df_monthly['fecha_dt'].max()
    for i in range(1, 4):
        idx = last_index + i
        projected = slope * idx + intercept
        future_month = (last_period + pd.offsets.MonthBegin(i)).strftime('%b %Y')
        future.append({
            'Mes': future_month,
            'Proyección neto': float(round(projected, 2)),
            'Comentario': 'Tendencia al alza 📈' if projected >= 0 else 'Revisar egresos 📉'
        })
    return pd.DataFrame(future)


def simulate_balance(df: pd.DataFrame, saldo_inicial: float, ingreso_mensual: float) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()
    monthly = df.resample('MS', on='fecha_dt').agg({'monto_signed': 'sum'})
    if len(monthly) == 0:
        return pd.DataFrame()
    gasto_promedio = abs(monthly[monthly['monto_signed'] < 0]['monto_signed'].mean()) if (monthly['monto_signed'] < 0).any() else 0
    ingreso_promedio_hist = monthly[monthly['monto_signed'] > 0]['monto_signed'].mean() if (monthly['monto_signed'] > 0).any() else 0
    gasto_promedio = gasto_promedio if not np.isnan(gasto_promedio) else 0
    ingreso_promedio_hist = ingreso_promedio_hist if not np.isnan(ingreso_promedio_hist) else 0

    balance = saldo_inicial
    rows = []
    today = pd.Timestamp.today().normalize()
    for i in range(6):
        mes = (today + pd.offsets.MonthBegin(i)).strftime('%b %Y')
        ingreso_real = ingreso_mensual if ingreso_mensual > 0 else ingreso_promedio_hist
        balance += ingreso_real
        balance -= gasto_promedio
        rows.append({
            'Mes': mes,
            'Ingreso previsto': round(ingreso_real, 2),
            'Gasto esperado': round(gasto_promedio, 2),
            'Saldo estimado': round(balance, 2),
            'Estado': 'Sano' if balance >= 0 else 'Revisar'
        })
    return pd.DataFrame(rows)


def add_record(section: str, payload: dict):
    data[section].append(payload)
    save_data(data)


def get_person(nombre: str) -> dict | None:
    return next((persona for persona in data['usuarios'] if persona['nombre'] == nombre), None)


def generate_feedback(section: str, entry: dict) -> dict:
    # Este motor centraliza la lógica de recomendaciones.
    # Cada bloque evalúa reglas de negocio basadas en entrevistas con stakeholders.
    # Ajustar los umbrales aquí impacta directamente en la generación de alertas UX.
    feedback = {'alertas': [], 'positivos': [], 'tips': []}
    df_mov = transactions_df()

    if section == 'movimientos':
        persona = entry['persona']
        persona_info = get_person(persona)
        ingreso_mensual = persona_info['ingresos'] if persona_info else 0
        fecha_evento = pd.to_datetime(entry['fecha'])
        persona_mov = df_mov[df_mov['persona'] == persona] if not df_mov.empty else pd.DataFrame()
        ultimos_30 = persona_mov[persona_mov['fecha_dt'] >= fecha_evento - pd.Timedelta(days=30)] if not persona_mov.empty else pd.DataFrame()
        gasto_30 = ultimos_30[ultimos_30['tipo'] == 'Gasto']['monto'].sum() if not ultimos_30.empty else 0
        ingreso_30 = ultimos_30[ultimos_30['tipo'] == 'Ingreso']['monto'].sum() if not ultimos_30.empty else 0
        neto_30 = ingreso_30 - gasto_30

        if entry['tipo'] == 'Ingreso':
            feedback['positivos'].append(f"Ingreso de ${entry['monto']:,.2f} registrado. Refuerza tu liquidez para {persona}.")
            if ingreso_30 > gasto_30:
                feedback['positivos'].append("Los ingresos del último mes superan a los gastos. Aprovecha para aportar a tus metas.")
        else:
            categoria = entry['categoria']
            feedback['tips'].append(f"Revisa el gasto en {categoria}. Considera si puede diferirse o reducirse.")
            if ingreso_mensual and entry['monto'] > ingreso_mensual * 0.35:
                feedback['alertas'].append("Este gasto supera el 35% de tus ingresos mensuales. Ajusta otros egresos para compensar.")
            if ingreso_mensual and gasto_30 > ingreso_mensual * 0.9:
                feedback['alertas'].append("En los últimos 30 días tus gastos están consumiendo casi todos tus ingresos. Prioriza gastos esenciales.")
            if neto_30 < 0:
                feedback['alertas'].append("Tu flujo neto de los últimos 30 días es negativo. Considera recortar gastos variables.")
            else:
                feedback['positivos'].append("Mantienes flujo positivo en el último mes. Excelente disciplina.")

    elif section == 'deudas':
        persona = entry['persona']
        persona_info = get_person(persona)
        ingreso_mensual = persona_info['ingresos'] if persona_info else 0
        df_deuda = pd.DataFrame(data['deudas'])
        persona_deuda = df_deuda[df_deuda['persona'] == persona] if not df_deuda.empty else pd.DataFrame()
        pago_total = persona_deuda['pago_mensual'].sum() if not persona_deuda.empty else entry['pago_mensual']
        saldo_total = persona_deuda['saldo'].sum() if not persona_deuda.empty else entry['saldo']

        feedback['tips'].append(f"Planifica abonos extra a tu {entry['tipo']} si recibes ingresos extraordinarios.")
        if ingreso_mensual:
            ratio_pago = pago_total / ingreso_mensual
            ratio_saldo = saldo_total / ingreso_mensual
            if ratio_pago > 0.35:
                feedback['alertas'].append("La suma de pagos mensuales supera el 35% de tus ingresos. Negocia plazos o reduce gastos.")
            if ratio_saldo > 6:
                feedback['alertas'].append("Tus deudas equivalen a más de 6 meses de ingresos. Traza un plan agresivo de amortización.")
            if ratio_pago <= 0.25 and entry['tasa'] < 25:
                feedback['positivos'].append("Nivel de deuda manejable. Mantén los pagos puntuales para mejorar tu score.")
        if entry['tasa'] >= 50:
            feedback['alertas'].append("La tasa es muy alta. Evalúa consolidar o refinanciar este compromiso.")

    elif section == 'metas':
        persona = entry['persona']
        persona_info = get_person(persona)
        ingreso_mensual = persona_info['ingresos'] if persona_info else 0
        aporte = entry.get('aportar', 0)
        if ingreso_mensual and aporte > ingreso_mensual * 0.3:
            feedback['alertas'].append("El aporte requerido supera el 30% de tus ingresos. Ajusta plazo o monto para que sea alcanzable.")
        elif aporte > 0:
            feedback['positivos'].append(f"Para lograr tu meta necesitas aportar ${aporte:,.2f} al mes. ¡Inclúyelo en tu presupuesto!")
        if ingreso_mensual and aporte <= ingreso_mensual * 0.2:
            feedback['tips'].append("Haz una transferencia automática mensual para asegurar el cumplimiento de la meta.")

    return feedback


def render_feedback(feedback: dict) -> None:
    # Separamos el render para facilitar futuras integraciones (notificaciones push, mail, etc.).
    for mensaje in feedback.get('alertas', []):
        st.markdown(f"<div class='alert-box'>{mensaje}</div>", unsafe_allow_html=True)
    for mensaje in feedback.get('positivos', []):
        st.markdown(f"<div class='success-box'>{mensaje}</div>", unsafe_allow_html=True)
    for mensaje in feedback.get('tips', []):
        st.info(mensaje)

# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.markdown(
    """
<div class="hero">
    <h1>FinFlow Objetivo</h1>
    <p>Registra tus datos financieros, visualiza el estado actual, anticipa el futuro y recibe alertas o
    recomendaciones útiles. Todo con un flujo natural y guiado.</p>
    <div class="step-flow">
        <div class="step-chip">1. Persona</div>
        <div class="step-chip">2. Movimiento</div>
        <div class="step-chip">3. Compromiso</div>
        <div class="step-chip">4. Meta</div>
        <div class="step-chip">5. Dashboard & Proyección</div>
    </div>
</div>
    """,
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "¿Dónde quieres trabajar?",
    ["📊 Dashboard", "👤 Persona", "💸 Movimiento", "📅 Compromiso", "🎯 Meta", "🔮 Proyección"]
)

# -----------------------------------------------------------------------------
# Secciones operativas
# -----------------------------------------------------------------------------
if page == "👤 Persona":
    # Esta sección define la base demográfica y se usa como llave lógica en el resto del sistema.
    # Diseñadores: mantener los textos concisos y alineados a tono consultivo.
    st.markdown("<div class='section-title'>Registra a la persona principal</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-subtitle'>Servirá para asociar movimientos y calcular capacidad de compromiso.</div>", unsafe_allow_html=True)

    with st.form("persona_form"):
        nombre = st.text_input("Nombre completo", placeholder="Ej: Sara Villalobos")
        ingresos = st.number_input("Ingresos mensuales netos", min_value=0.0, value=8500.0, step=500.0)
        perfil = st.selectbox("Perfil de riesgo", ["Conservador", "Moderado", "Agresivo"])
        descripcion = st.text_area("Notas (opcional)", placeholder="Ej: Desea crear fondo de emergencia")
        submitted = st.form_submit_button("Guardar persona")
        if submitted:
            if nombre.strip():
                add_record('usuarios', {
                    'nombre': nombre.strip(),
                    'ingresos': ingresos,
                    'perfil': perfil,
                    'descripcion': descripcion,
                    'fecha': datetime.now().strftime('%Y-%m-%d')
                })
                st.markdown("<div class='success-box'>Persona agregada. Ahora puedes registrar movimientos.</div>", unsafe_allow_html=True)
            else:
                st.error("El nombre es obligatorio.")

    if data['usuarios']:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.markdown("**Personas registradas recientemente:**")
        for persona in data['usuarios'][-5:]:
            st.write(f"• **{persona['nombre']}** – {persona['perfil']} – ${persona['ingresos']:,.0f}/mes")
        st.markdown("</div>", unsafe_allow_html=True)

elif page == "💸 Movimiento":
    # Punto crítico de interacción: aquí se dispara el motor de feedback inmediato.
    # Evita añadir demasiados campos para reducir fricción en la captura diaria.
    st.markdown("<div class='section-title'>Registrar ingreso o gasto</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-subtitle'>Captura el flujo diario. Clasificaremos por categoría y tipo.</div>", unsafe_allow_html=True)

    if not data['usuarios']:
        st.warning("Primero registra al menos una persona en la sección anterior.")
    else:
        categorias = list(CATEGORY_MAP.keys())
        with st.form("mov_form"):
            persona = st.selectbox("Persona", data['usuarios'], format_func=lambda x: x['nombre'])
            fecha = st.date_input("Fecha", value=date.today())
            tipo = st.selectbox("Tipo", ["Ingreso", "Gasto"])
            categoria = st.selectbox("Categoría", categorias, format_func=lambda x: f"{CATEGORY_ICONS[x]} {x}")
            descripcion = st.text_input("Descripción", placeholder="Ej: Venta de consultoría" if tipo == "Ingreso" else "Ej: Pago de servicios")
            monto = st.number_input("Monto", min_value=0.01, value=250.0, step=50.0)
            enviar = st.form_submit_button("Guardar movimiento")
            if enviar:
                nuevo_mov = {
                    'persona': persona['nombre'],
                    'fecha': fecha.strftime('%Y-%m-%d'),
                    'tipo': tipo,
                    'categoria': categoria,
                    'descripcion': descripcion,
                    'monto': monto
                }
                add_record('movimientos', nuevo_mov)
                st.markdown("<div class='success-box'>Movimiento registrado.</div>", unsafe_allow_html=True)
                render_feedback(generate_feedback('movimientos', nuevo_mov))

elif page == "📅 Compromiso":
    # Gestiona deudas activas y ratios de pago; cualquier cambio requerirá ajustar thresholds en generate_feedback.
    st.markdown("<div class='section-title'>Añadir deuda o compromiso</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-subtitle'>Seguimos tu ratio deuda/ingreso para generar alertas.</div>", unsafe_allow_html=True)

    if not data['usuarios']:
        st.warning("Registra primero una persona")
    else:
        with st.form("deuda_form"):
            persona = st.selectbox("Persona", data['usuarios'], format_func=lambda x: x['nombre'])
            tipo = st.selectbox("Tipo compromiso", ["Tarjeta", "Préstamo personal", "Hipoteca", "Educación", "Otro"])
            saldo = st.number_input("Saldo actual", min_value=0.01, value=5000.0, step=100.0)
            pago = st.number_input("Pago mensual", min_value=0.01, value=500.0, step=50.0)
            tasa = st.slider("Interés anual (aprox)", min_value=0, max_value=80, value=30)
            enviar = st.form_submit_button("Guardar compromiso")
            if enviar:
                nueva_deuda = {
                    'persona': persona['nombre'],
                    'tipo': tipo,
                    'saldo': saldo,
                    'pago_mensual': pago,
                    'tasa': tasa,
                    'fecha': datetime.now().strftime('%Y-%m-%d')
                }
                add_record('deudas', nueva_deuda)
                st.markdown("<div class='success-box'>Compromiso guardado. Se incluye en los KPIs.</div>", unsafe_allow_html=True)
                render_feedback(generate_feedback('deudas', nueva_deuda))

elif page == "🎯 Meta":
    # El aporte mensual se calcula automáticamente; esto alimenta simulaciones y recomendaciones.
    st.markdown("<div class='section-title'>Definir meta de ahorro o inversión</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-subtitle'>Para calcular recomendación de aportes futuros.</div>", unsafe_allow_html=True)

    if not data['usuarios']:
        st.warning("Registra primero una persona")
    else:
        with st.form("meta_form"):
            persona = st.selectbox("Persona", data['usuarios'], format_func=lambda x: x['nombre'])
            objetivo = st.text_input("Meta", placeholder="Ej: Fondo de emergencia 6 meses")
            monto = st.number_input("Monto objetivo", min_value=0.01, value=20000.0, step=500.0)
            plazo = st.slider("Plazo (meses)", min_value=1, max_value=60, value=12)
            enviar = st.form_submit_button("Guardar meta")
            if enviar:
                nueva_meta = {
                    'persona': persona['nombre'],
                    'objetivo': objetivo,
                    'monto': monto,
                    'plazo': plazo,
                    'aportar': round(monto / plazo, 2),
                    'fecha': datetime.now().strftime('%Y-%m-%d')
                }
                add_record('metas', nueva_meta)
                st.markdown("<div class='success-box'>Meta registrada. Ver recomendaciones en dashboard.</div>", unsafe_allow_html=True)
                render_feedback(generate_feedback('metas', nueva_meta))

elif page == "📊 Dashboard":
    # Vista ejecutiva: diseñadores pueden reorganizar tarjetas, pero mantener prioridades (distribución → KPIs → alertas).
    st.markdown("<div class='section-title'>Centro de control</div>", unsafe_allow_html=True)
    df_mov = transactions_df()

    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("Distribución de gastos")
        if not df_mov.empty and (df_mov['tipo'] == 'Gasto').any():
            gastos = df_mov[df_mov['tipo'] == 'Gasto']
            fig = px.sunburst(
                gastos,
                path=['clasificacion', 'categoria'],
                values='monto',
                color='clasificacion',
                color_discrete_map={'Necesario': '#2563eb', 'Variable': '#f97316', 'Inversión': '#22c55e', 'Objetivo': '#0ea5e9'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Registra algunos gastos para ver la distribución.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("Resumen rápido")
        total_ingresos = df_mov[df_mov['tipo'] == 'Ingreso']['monto'].sum() if not df_mov.empty else 0
        total_gastos = df_mov[df_mov['tipo'] == 'Gasto']['monto'].sum() if not df_mov.empty else 0
        flujo = total_ingresos - total_gastos
        st.metric("Ingresos", f"${total_ingresos:,.2f}")
        st.metric("Gastos", f"${total_gastos:,.2f}")
        st.metric("Flujo neto", f"${flujo:,.2f}", delta=f"${flujo:,.2f}")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='panel'>", unsafe_allow_html=True)
    st.subheader("Alertas y recomendaciones")
    alertas = []
    if data['deudas'] and data['usuarios']:
        df_deuda = pd.DataFrame(data['deudas'])
        df_users = pd.DataFrame(data['usuarios'])
        deuda_total = df_deuda['saldo'].sum()
        ingresos_total = df_users['ingresos'].sum()
        ratio = deuda_total / ingresos_total if ingresos_total else 0
        if ratio > 6:
            alertas.append("El saldo de deuda supera 6 meses de ingreso. Considera un plan de reducción.")
        elif ratio > 3:
            alertas.append("La deuda equivale a más de 3 meses de ingreso. Ajusta pagos o gastos.")
    if df_mov.empty:
        alertas.append("Registra tus primeros movimientos para generar análisis.")
    else:
        gastos_categoria = df_mov[df_mov['tipo'] == 'Gasto'].groupby('categoria')['monto'].sum()
        if not gastos_categoria.empty:
            categoria_top = gastos_categoria.idxmax()
            if gastos_categoria[categoria_top] > 0.4 * gastos_categoria.sum():
                alertas.append(f"{CATEGORY_ICONS.get(categoria_top, '')} {categoria_top} representa más del 40% de tus gastos.")
    if alertas:
        for mensaje in alertas:
            st.markdown(f"<div class='alert-box'>{mensaje}</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='success-box'>Sin alertas por ahora. ¡Buen equilibrio!</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "🔮 Proyección":
    # Incluye proyecciones estadísticas simples; si se migra a modelos avanzados, reemplazar forecast_cash_flow.
    st.markdown("<div class='section-title'>Proyección y simulación futura</div>", unsafe_allow_html=True)
    df_mov = transactions_df()
    if df_mov.empty:
        st.info("Necesitas registrar movimientos para proyectar.")
    else:
        forecast = forecast_cash_flow(df_mov)
        if forecast.empty:
            st.info("Aún no hay suficiente historial para proyectar. Registra movimientos con fechas reales.")
        else:
            st.markdown("<div class='panel'>", unsafe_allow_html=True)
            st.subheader("Proyección (neto mensual esperado)")
            st.dataframe(forecast, hide_index=True)
            trend_df = df_mov.resample('MS', on='fecha_dt')['monto_signed'].sum().reset_index()
            trend_df['Tipo'] = 'Histórico'
            forecast_chart = forecast.copy()
            forecast_chart['fecha_dt'] = pd.to_datetime(forecast_chart['Mes']) + pd.offsets.MonthBegin(0)
            forecast_chart['monto_signed'] = forecast_chart['Proyección neto']
            forecast_chart['Tipo'] = 'Proyección'
            combined = pd.concat([trend_df[['fecha_dt','monto_signed','Tipo']], forecast_chart[['fecha_dt','monto_signed','Tipo']]])
            fig = px.line(
                combined,
                x='fecha_dt',
                y='monto_signed',
                color='Tipo',
                markers=True,
                color_discrete_map={'Histórico': '#2563eb', 'Proyección': '#22c55e'}
            )
            fig.update_layout(xaxis_title="Mes", yaxis_title="Flujo neto", template="simple_white")
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("Simulación de saldo futuro")
        col_sim1, col_sim2 = st.columns(2)
        with col_sim1:
            saldo_inicial = st.number_input("Saldo actual (estimado)", min_value=-100000.0, value=5000.0, step=500.0)
        with col_sim2:
            ingreso_mensual_plan = st.number_input(
                "Ingreso mensual esperado a futuro",
                min_value=0.0,
                value=0.0,
                step=500.0,
                help="Si lo dejas en 0 tomaremos el promedio histórico de ingresos." 
            )
        sim = simulate_balance(df_mov, saldo_inicial, ingreso_mensual_plan)
        if sim.empty:
            st.info("Se necesitan al menos dos meses de información para simular saldo futuro.")
        else:
            st.dataframe(sim, hide_index=True)
            fig_sim = px.bar(sim, x='Mes', y='Saldo estimado', color='Estado', color_discrete_map={'Sano': '#16a34a', 'Revisar': '#dc2626'})
            fig_sim.update_layout(template="simple_white", yaxis_title="Saldo", xaxis_title="Mes")
            st.plotly_chart(fig_sim, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

# Footer
st.markdown(
    """
<div style="text-align:center; color: var(--muted); font-size:0.9rem; margin-top:2rem;">
    FinFlow Objetivo – Visualiza el presente, controla el riesgo y mira hacia el futuro.
</div>
    """,
    unsafe_allow_html=True
)
