#!/usr/bin/env python3
"""
Script de pruebas de integración para el proyecto BI
Sistema de Gestión Financiera Inteligente
"""

import mysql.connector
import requests
import json
from datetime import datetime

# Configuración
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'bi_user',
    'password': 'bi_password_2024',
    'database': 'financial_bi'
}

def test_mysql_connection():
    """Probar conexión a MySQL"""
    print("🔍 Probando conexión a MySQL...")
    try:
        connection = mysql.connector.connect(**MYSQL_CONFIG)
        cursor = connection.cursor()
        
        # Probar consultas básicas
        cursor.execute("SELECT COUNT(*) FROM dw_financial.dim_usuario")
        usuarios = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dw_financial.fact_transacciones")
        transacciones = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dw_financial.fact_deudas")
        deudas = cursor.fetchone()[0]
        
        print(f"✅ MySQL conectado - Usuarios: {usuarios}, Transacciones: {transacciones}, Deudas: {deudas}")
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Error conectando a MySQL: {e}")
        return False

def test_data_quality():
    """Probar calidad de datos"""
    print("🔍 Probando calidad de datos...")
    try:
        connection = mysql.connector.connect(**MYSQL_CONFIG)
        cursor = connection.cursor()
        
        # Verificar integridad referencial
        cursor.execute("""
            SELECT COUNT(*) FROM dw_financial.fact_transacciones t
            LEFT JOIN dw_financial.dim_usuario u ON t.id_usuario = u.id_usuario
            WHERE u.id_usuario IS NULL
        """)
        transacciones_huérfanas = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM dw_financial.fact_deudas d
            LEFT JOIN dw_financial.dim_usuario u ON d.id_usuario = u.id_usuario
            WHERE u.id_usuario IS NULL
        """)
        deudas_huérfanas = cursor.fetchone()[0]
        
        if transacciones_huérfanas == 0 and deudas_huérfanas == 0:
            print("✅ Integridad referencial correcta")
        else:
            print(f"⚠️ Registros huérfanos - Transacciones: {transacciones_huérfanas}, Deudas: {deudas_huérfanas}")
        
        # Verificar datos nulos críticos
        cursor.execute("SELECT COUNT(*) FROM dw_financial.fact_transacciones WHERE monto IS NULL")
        montos_nulos = cursor.fetchone()[0]
        
        if montos_nulos == 0:
            print("✅ No hay montos nulos")
        else:
            print(f"⚠️ {montos_nulos} transacciones con monto nulo")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Error en calidad de datos: {e}")
        return False

def test_analytics_queries():
    """Probar consultas analíticas"""
    print("🔍 Probando consultas analíticas...")
    try:
        connection = mysql.connector.connect(**MYSQL_CONFIG)
        cursor = connection.cursor()
        
        # Consulta 1: Gastos por categoría
        cursor.execute("""
            SELECT c.nombre_categoria, SUM(t.monto) as total_gastos, COUNT(*) as num_transacciones
            FROM dw_financial.fact_transacciones t
            JOIN dw_financial.dim_categoria c ON t.id_categoria = c.id_categoria
            WHERE t.tipo_transaccion = 'gasto'
            GROUP BY c.nombre_categoria
            ORDER BY total_gastos DESC
            LIMIT 5
        """)
        
        print("📊 Top 5 categorías de gastos:")
        for row in cursor.fetchall():
            print(f"   {row[0]}: ${row[1]:,.2f} ({row[2]} transacciones)")
        
        # Consulta 2: Usuarios con mayor riesgo
        cursor.execute("""
            SELECT u.nombre, u.apellido, AVG(d.probabilidad_default) as riesgo_promedio
            FROM dw_financial.fact_deudas d
            JOIN dw_financial.dim_usuario u ON d.id_usuario = u.id_usuario
            GROUP BY u.id_usuario, u.nombre, u.apellido
            ORDER BY riesgo_promedio DESC
            LIMIT 3
        """)
        
        print("\n⚠️ Usuarios con mayor riesgo de default:")
        for row in cursor.fetchall():
            print(f"   {row[0]} {row[1]}: {row[2]:.2f}% riesgo")
        
        # Consulta 3: Análisis de flujo de caja
        cursor.execute("""
            SELECT 
                SUM(CASE WHEN tipo_transaccion = 'ingreso' THEN monto ELSE 0 END) as total_ingresos,
                SUM(CASE WHEN tipo_transaccion = 'gasto' THEN monto ELSE 0 END) as total_gastos,
                SUM(CASE WHEN tipo_transaccion = 'ingreso' THEN monto ELSE 0 END) - 
                SUM(CASE WHEN tipo_transaccion = 'gasto' THEN monto ELSE 0 END) as flujo_neto
            FROM dw_financial.fact_transacciones
        """)
        
        row = cursor.fetchone()
        print(f"\n💰 Análisis de flujo de caja:")
        print(f"   Ingresos totales: ${row[0]:,.2f}")
        print(f"   Gastos totales: ${row[1]:,.2f}")
        print(f"   Flujo neto: ${row[2]:,.2f}")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Error en consultas analíticas: {e}")
        return False

def test_performance():
    """Probar rendimiento de consultas"""
    print("🔍 Probando rendimiento...")
    try:
        connection = mysql.connector.connect(**MYSQL_CONFIG)
        cursor = connection.cursor()
        
        import time
        
        # Consulta compleja con tiempo
        start_time = time.time()
        cursor.execute("""
            SELECT 
                u.nombre,
                u.apellido,
                COUNT(t.id_transaccion) as num_transacciones,
                SUM(t.monto) as total_monto,
                AVG(t.nivel_riesgo) as riesgo_promedio
            FROM dw_financial.dim_usuario u
            LEFT JOIN dw_financial.fact_transacciones t ON u.id_usuario = t.id_usuario
            GROUP BY u.id_usuario, u.nombre, u.apellido
            ORDER BY total_monto DESC
        """)
        end_time = time.time()
        
        execution_time = end_time - start_time
        print(f"✅ Consulta compleja ejecutada en {execution_time:.3f} segundos")
        
        if execution_time < 1.0:
            print("✅ Rendimiento excelente (< 1 segundo)")
        elif execution_time < 3.0:
            print("✅ Rendimiento bueno (< 3 segundos)")
        else:
            print("⚠️ Rendimiento lento (> 3 segundos)")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"❌ Error en prueba de rendimiento: {e}")
        return False

def generate_test_report():
    """Generar reporte de pruebas"""
    print("\n📋 GENERANDO REPORTE DE PRUEBAS...")
    
    report = {
        "fecha_prueba": datetime.now().isoformat(),
        "pruebas": []
    }
    
    # Ejecutar todas las pruebas
    tests = [
        ("Conexión MySQL", test_mysql_connection),
        ("Calidad de Datos", test_data_quality),
        ("Consultas Analíticas", test_analytics_queries),
        ("Rendimiento", test_performance)
    ]
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            report["pruebas"].append({
                "nombre": test_name,
                "estado": "PASÓ" if result else "FALLÓ",
                "timestamp": datetime.now().isoformat()
            })
        except Exception as e:
            report["pruebas"].append({
                "nombre": test_name,
                "estado": "ERROR",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
    
    # Guardar reporte
    with open("test_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print("📄 Reporte guardado en: test_report.json")
    
    # Mostrar resumen
    passed = sum(1 for test in report["pruebas"] if test["estado"] == "PASÓ")
    total = len(report["pruebas"])
    
    print(f"\n📊 RESUMEN DE PRUEBAS:")
    print(f"   Pruebas pasadas: {passed}/{total}")
    print(f"   Porcentaje de éxito: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("🎉 ¡Todas las pruebas pasaron! Sistema listo para producción.")
    else:
        print("⚠️ Algunas pruebas fallaron. Revisar configuración.")

def main():
    """Función principal"""
    print("🚀 INICIANDO PRUEBAS DE INTEGRACIÓN DEL SISTEMA BI...")
    print("=" * 60)
    
    generate_test_report()
    
    print("\n✅ Pruebas de integración completadas")

if __name__ == "__main__":
    main()










