#!/bin/bash
# Script para instalar herramientas BI sin permisos de administrador

echo "🚀 INSTALANDO HERRAMIENTAS BI DISPONIBLES..."

# Crear directorios
mkdir -p ~/bi_tools
cd ~/bi_tools

# 1. INSTALAR KNIME (si está disponible)
echo "🔬 Intentando instalar KNIME..."
if command -v wget >/dev/null 2>&1; then
    # Intentar descargar KNIME
    wget -q --spider https://download.knime.org/analytics-platform/4.7/knime_4.7.0.linux.gtk.x86_64.tar.gz
    if [ $? -eq 0 ]; then
        echo "📥 Descargando KNIME..."
        wget https://download.knime.org/analytics-platform/4.7/knime_4.7.0.linux.gtk.x86_64.tar.gz
        tar -xzf knime_4.7.0.linux.gtk.x86_64.tar.gz
        ln -s knime_4.7.0 knime
        echo "✅ KNIME instalado en ~/bi_tools/knime"
    else
        echo "⚠️ KNIME no disponible en la URL"
    fi
else
    echo "⚠️ wget no disponible"
fi

# 2. INSTALAR HERRAMIENTAS PYTHON
echo "🐍 Instalando herramientas Python..."
pip3 install --user pandas numpy matplotlib seaborn plotly dash streamlit

# 3. CREAR DASHBOARD CON STREAMLIT
echo "📊 Creando dashboard con Streamlit..."
cat > ~/bi_tools/dashboard.py << 'EOF'
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import random

# Configurar página
st.set_page_config(
    page_title="Sistema BI Financiero",
    page_icon="💰",
    layout="wide"
)

# Título principal
st.title("💰 Sistema BI de Gestión Financiera")
st.markdown("---")

# Cargar datos si existen
@st.cache_data
def load_data():
    try:
        with open('datos_bi_20250929_181312.json', 'r') as f:
            return json.load(f)
    except:
        return None

data = load_data()

if data:
    # KPIs principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("👥 Usuarios", len(data['usuarios']))
    
    with col2:
        st.metric("💳 Transacciones", len(data['transacciones']))
    
    with col3:
        st.metric("🏦 Deudas", len(data['deudas']))
    
    with col4:
        st.metric("📈 Inversiones", len(data['inversiones']))
    
    # Análisis de gastos
    st.subheader("📊 Análisis de Gastos por Categoría")
    
    gastos_df = pd.DataFrame([t for t in data['transacciones'] if t['tipo'] == 'gasto'])
    if not gastos_df.empty:
        gastos_por_categoria = gastos_df.groupby('categoria')['monto'].sum().sort_values(ascending=False)
        
        fig = px.bar(
            x=gastos_por_categoria.index,
            y=gastos_por_categoria.values,
            title="Gastos por Categoría",
            labels={'x': 'Categoría', 'y': 'Monto ($)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Análisis de riesgo
    st.subheader("⚠️ Análisis de Riesgo")
    
    riesgo_df = pd.DataFrame(data['deudas'])
    if not riesgo_df.empty:
        riesgo_por_usuario = riesgo_df.groupby('usuario')['probabilidad_default'].mean().sort_values(ascending=False)
        
        fig = px.bar(
            x=riesgo_por_usuario.index,
            y=riesgo_por_usuario.values,
            title="Riesgo de Default por Usuario (%)",
            labels={'x': 'Usuario', 'y': 'Riesgo (%)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Alertas
    st.subheader("🚨 Alertas del Sistema")
    
    alertas_criticas = [d for d in data['deudas'] if d['probabilidad_default'] > 40]
    if alertas_criticas:
        for alerta in alertas_criticas:
            st.error(f"⚠️ {alerta['usuario']}: {alerta['probabilidad_default']:.1f}% riesgo de default")
    else:
        st.success("✅ No hay alertas críticas")
    
    # Recomendaciones
    st.subheader("💡 Recomendaciones de Inversión")
    
    inversiones_df = pd.DataFrame(data['inversiones'])
    if not inversiones_df.empty:
        recomendaciones = inversiones_df[inversiones_df['score_recomendacion'] > 80]
        
        for _, rec in recomendaciones.iterrows():
            st.info(f"⭐ {rec['usuario']}: {rec['tipo_inversion']} - Score: {rec['score_recomendacion']}/100")
    
    # Análisis de flujo financiero
    st.subheader("💸 Análisis de Flujo Financiero")
    
    transacciones_df = pd.DataFrame(data['transacciones'])
    ingresos = transacciones_df[transacciones_df['tipo'] == 'ingreso']['monto'].sum()
    gastos = transacciones_df[transacciones_df['tipo'] == 'gasto']['monto'].sum()
    flujo_neto = ingresos - gastos
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("💰 Ingresos", f"${ingresos:,.2f}")
    with col2:
        st.metric("💸 Gastos", f"${gastos:,.2f}")
    with col3:
        st.metric("📊 Flujo Neto", f"${flujo_neto:,.2f}", delta=f"{flujo_neto:,.2f}")
    
    if flujo_neto > 0:
        st.success("✅ Flujo positivo - Capacidad de ahorro")
    else:
        st.error("❌ Flujo negativo - Revisar gastos")

else:
    st.error("❌ No se encontraron datos. Ejecuta primero: python3 demo_system.py")

# Footer
st.markdown("---")
st.markdown("🔗 **Sistema BI de Gestión Financiera** - Desarrollado con Streamlit")
EOF

# 4. CREAR SCRIPT DE INICIO
echo "🔧 Creando scripts de inicio..."
cat > ~/start_bi_dashboard.sh << 'EOF'
#!/bin/bash
echo "🚀 Iniciando Dashboard BI..."
cd ~/bi_tools
streamlit run dashboard.py --server.port 8501 --server.address 0.0.0.0
EOF
chmod +x ~/start_bi_dashboard.sh

# 5. CREAR SCRIPT DE ANÁLISIS
cat > ~/bi_tools/analisis_avanzado.py << 'EOF'
#!/usr/bin/env python3
"""
Análisis avanzado del sistema BI
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import json

def cargar_datos():
    """Cargar datos del sistema"""
    try:
        with open('datos_bi_20250929_181312.json', 'r') as f:
            return json.load(f)
    except:
        print("❌ No se encontraron datos")
        return None

def analisis_clustering():
    """Análisis de clustering de usuarios"""
    print("🔍 Análisis de Clustering de Usuarios")
    print("=" * 50)
    
    data = cargar_datos()
    if not data:
        return
    
    # Preparar datos para clustering
    usuarios_df = pd.DataFrame(data['usuarios'])
    transacciones_df = pd.DataFrame(data['transacciones'])
    
    # Calcular métricas por usuario
    metricas_usuarios = []
    for usuario in data['usuarios']:
        nombre = usuario['nombre']
        
        # Gastos del usuario
        gastos_usuario = [t for t in data['transacciones'] 
                         if t['usuario'] == nombre and t['tipo'] == 'gasto']
        total_gastos = sum(g['monto'] for g in gastos_usuario)
        
        # Ingresos del usuario
        ingresos_usuario = [t for t in data['transacciones'] 
                          if t['usuario'] == nombre and t['tipo'] == 'ingreso']
        total_ingresos = sum(i['monto'] for i in ingresos_usuario)
        
        # Deudas del usuario
        deudas_usuario = [d for d in data['deudas'] if d['usuario'] == nombre]
        total_deudas = sum(d['saldo_actual'] for d in deudas_usuario)
        
        metricas_usuarios.append({
            'usuario': nombre,
            'ingresos': total_ingresos,
            'gastos': total_gastos,
            'deudas': total_deudas,
            'ratio_gastos_ingresos': total_gastos / total_ingresos if total_ingresos > 0 else 0,
            'ratio_deudas_ingresos': total_deudas / total_ingresos if total_ingresos > 0 else 0
        })
    
    df_metricas = pd.DataFrame(metricas_usuarios)
    
    # Clustering
    X = df_metricas[['ratio_gastos_ingresos', 'ratio_deudas_ingresos']].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    kmeans = KMeans(n_clusters=3, random_state=42)
    clusters = kmeans.fit_predict(X_scaled)
    
    df_metricas['cluster'] = clusters
    
    # Mostrar resultados
    for cluster in range(3):
        usuarios_cluster = df_metricas[df_metricas['cluster'] == cluster]
        print(f"\n📊 Cluster {cluster + 1}:")
        for _, usuario in usuarios_cluster.iterrows():
            print(f"   👤 {usuario['usuario']}")
            print(f"      Ratio gastos/ingresos: {usuario['ratio_gastos_ingresos']:.2f}")
            print(f"      Ratio deudas/ingresos: {usuario['ratio_deudas_ingresos']:.2f}")

def analisis_tendencias():
    """Análisis de tendencias temporales"""
    print("\n📈 Análisis de Tendencias Temporales")
    print("=" * 50)
    
    data = cargar_datos()
    if not data:
        return
    
    transacciones_df = pd.DataFrame(data['transacciones'])
    transacciones_df['fecha'] = pd.to_datetime(transacciones_df['fecha'])
    transacciones_df['mes'] = transacciones_df['fecha'].dt.to_period('M')
    
    # Gastos por mes
    gastos_mensuales = transacciones_df[transacciones_df['tipo'] == 'gasto'].groupby('mes')['monto'].sum()
    
    print("💰 Gastos por mes:")
    for mes, monto in gastos_mensuales.items():
        print(f"   {mes}: ${monto:,.2f}")
    
    # Tendencias
    if len(gastos_mensuales) > 1:
        tendencia = gastos_mensuales.pct_change().mean()
        if tendencia > 0.1:
            print(f"📈 Tendencia creciente: {tendencia:.1%}")
        elif tendencia < -0.1:
            print(f"📉 Tendencia decreciente: {tendencia:.1%}")
        else:
            print(f"📊 Tendencia estable: {tendencia:.1%}")

def main():
    """Función principal"""
    print("🚀 ANÁLISIS AVANZADO DEL SISTEMA BI")
    print("=" * 60)
    
    analisis_clustering()
    analisis_tendencias()
    
    print("\n✅ Análisis completado")

if __name__ == "__main__":
    main()
EOF

chmod +x ~/bi_tools/analisis_avanzado.py

echo "✅ Herramientas instaladas correctamente"
echo ""
echo "📋 Para usar el sistema:"
echo "   1. Dashboard web: ~/start_bi_dashboard.sh"
echo "   2. Análisis avanzado: python3 ~/bi_tools/analisis_avanzado.py"
echo "   3. Sistema demo: python3 demo_system.py"
echo ""
echo "🌐 Dashboard web: http://localhost:8501"
echo "🎉 ¡Sistema BI listo para usar!"










