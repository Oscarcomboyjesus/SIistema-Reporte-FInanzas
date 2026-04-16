#!/usr/bin/env python3
"""
Script para generar datos de muestra para el proyecto BI
Sistema de Gestión Financiera Inteligente
"""

import mysql.connector
import random
from datetime import datetime, timedelta
import json

# Configuración de conexión
config = {
    'host': 'localhost',
    'user': 'bi_user',
    'password': 'bi_password_2024',
    'database': 'financial_bi'
}

def conectar_mysql():
    """Conectar a MySQL"""
    try:
        connection = mysql.connector.connect(**config)
        return connection
    except mysql.connector.Error as err:
        print(f"Error conectando a MySQL: {err}")
        return None

def generar_transacciones(connection, num_transacciones=1000):
    """Generar transacciones de muestra"""
    cursor = connection.cursor()
    
    # Obtener usuarios y categorías
    cursor.execute("SELECT id_usuario FROM dw_financial.dim_usuario")
    usuarios = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id_categoria FROM dw_financial.dim_categoria")
    categorias = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id_tiempo FROM dw_financial.dim_tiempo ORDER BY fecha DESC LIMIT 30")
    fechas = [row[0] for row in cursor.fetchall()]
    
    # Generar transacciones
    transacciones = []
    tipos = ['gasto', 'ingreso', 'transferencia']
    descripciones_gasto = [
        'Supermercado', 'Gasolina', 'Renta', 'Restaurante', 'Cine', 'Uber',
        'Ropa', 'Médico', 'Farmacia', 'Netflix', 'Gym', 'Librería',
        'Transporte público', 'Café', 'Almuerzo', 'Cena', 'Compras online'
    ]
    
    for i in range(num_transacciones):
        usuario = random.choice(usuarios)
        categoria = random.choice(categorias)
        fecha = random.choice(fechas)
        tipo = random.choice(tipos)
        
        if tipo == 'gasto':
            monto = round(random.uniform(10, 500), 2)
            descripcion = random.choice(descripciones_gasto)
        elif tipo == 'ingreso':
            monto = round(random.uniform(1000, 15000), 2)
            descripcion = 'Salario'
        else:
            monto = round(random.uniform(50, 2000), 2)
            descripcion = 'Transferencia'
        
        nivel_riesgo = random.randint(1, 5)
        prediccion_deuda = round(random.uniform(0, 50), 2)
        
        transacciones.append((
            usuario, categoria, fecha, monto, tipo, descripcion,
            'clasificacion_ia', nivel_riesgo, prediccion_deuda
        ))
    
    # Insertar transacciones
    insert_query = """
    INSERT INTO dw_financial.fact_transacciones 
    (id_usuario, id_categoria, id_tiempo, monto, tipo_transaccion, descripcion, 
     clasificacion_ia, nivel_riesgo, prediccion_deuda)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    cursor.executemany(insert_query, transacciones)
    connection.commit()
    print(f"✅ {num_transacciones} transacciones generadas")

def generar_deudas(connection, num_deudas=50):
    """Generar deudas de muestra"""
    cursor = connection.cursor()
    
    # Obtener datos necesarios
    cursor.execute("SELECT id_usuario FROM dw_financial.dim_usuario")
    usuarios = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id_tipo_deuda FROM dw_financial.dim_tipo_deuda")
    tipos_deuda = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id_tiempo FROM dw_financial.dim_tiempo ORDER BY fecha DESC LIMIT 10")
    fechas = [row[0] for row in cursor.fetchall()]
    
    deudas = []
    for i in range(num_deudas):
        usuario = random.choice(usuarios)
        tipo_deuda = random.choice(tipos_deuda)
        fecha = random.choice(fechas)
        
        monto_original = round(random.uniform(1000, 50000), 2)
        saldo_actual = round(monto_original * random.uniform(0.1, 0.9), 2)
        interes = round(random.uniform(5, 30), 2)
        
        # Fecha de vencimiento entre 1 mes y 2 años
        dias_vencimiento = random.randint(30, 730)
        fecha_vencimiento = datetime.now() + timedelta(days=dias_vencimiento)
        
        probabilidad_default = round(random.uniform(0, 50), 2)
        score_credito = random.randint(600, 850)
        
        deudas.append((
            usuario, tipo_deuda, fecha, monto_original, saldo_actual,
            interes, fecha_vencimiento, probabilidad_default, score_credito
        ))
    
    insert_query = """
    INSERT INTO dw_financial.fact_deudas 
    (id_usuario, id_tipo_deuda, id_tiempo, monto_original, saldo_actual,
     interes, fecha_vencimiento, probabilidad_default, score_credito)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    cursor.executemany(insert_query, deudas)
    connection.commit()
    print(f"✅ {num_deudas} deudas generadas")

def generar_inversiones(connection, num_inversiones=30):
    """Generar inversiones de muestra"""
    cursor = connection.cursor()
    
    cursor.execute("SELECT id_usuario FROM dw_financial.dim_usuario")
    usuarios = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id_tipo_inversion FROM dw_financial.dim_tipo_inversion")
    tipos_inversion = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT id_tiempo FROM dw_financial.dim_tiempo ORDER BY fecha DESC LIMIT 20")
    fechas = [row[0] for row in cursor.fetchall()]
    
    inversiones = []
    for i in range(num_inversiones):
        usuario = random.choice(usuarios)
        tipo_inversion = random.choice(tipos_inversion)
        fecha = random.choice(fechas)
        
        monto_invertido = round(random.uniform(1000, 100000), 2)
        rendimiento_esperado = round(random.uniform(3, 20), 2)
        riesgo = random.randint(1, 5)
        
        recomendaciones = ['conservador', 'moderado', 'agresivo']
        recomendacion_ia = random.choice(recomendaciones)
        score_recomendacion = random.randint(60, 95)
        
        inversiones.append((
            usuario, tipo_inversion, fecha, monto_invertido,
            rendimiento_esperado, riesgo, recomendacion_ia, score_recomendacion
        ))
    
    insert_query = """
    INSERT INTO dw_financial.fact_inversiones 
    (id_usuario, id_tipo_inversion, id_tiempo, monto_invertido,
     rendimiento_esperado, riesgo, recomendacion_ia, score_recomendacion)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    cursor.executemany(insert_query, inversiones)
    connection.commit()
    print(f"✅ {num_inversiones} inversiones generadas")

def main():
    """Función principal"""
    print("🚀 GENERANDO DATOS DE MUESTRA PARA PROYECTO BI...")
    
    # Conectar a MySQL
    connection = conectar_mysql()
    if not connection:
        return
    
    try:
        # Generar datos
        generar_transacciones(connection, 1000)
        generar_deudas(connection, 50)
        generar_inversiones(connection, 30)
        
        # Mostrar resumen
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM dw_financial.fact_transacciones")
        transacciones = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dw_financial.fact_deudas")
        deudas = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dw_financial.fact_inversiones")
        inversiones = cursor.fetchone()[0]
        
        print("\n📊 RESUMEN DE DATOS GENERADOS:")
        print(f"   Transacciones: {transacciones}")
        print(f"   Deudas: {deudas}")
        print(f"   Inversiones: {inversiones}")
        print(f"   Total registros: {transacciones + deudas + inversiones}")
        
        print("\n✅ Datos de muestra generados exitosamente")
        
    except Exception as e:
        print(f"❌ Error generando datos: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    main()










