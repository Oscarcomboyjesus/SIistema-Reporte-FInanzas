#!/usr/bin/env python3
"""
Script para crear usuarios de demostración con datos completos
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime, date, timedelta

# Rutas de archivos
USERS_PATH = Path(__file__).with_name("finflow_auth.json")
DATA_PATH = Path(__file__).with_name("finflow_users.json")


def hash_password(password: str) -> str:
    """Hash simple de contraseña"""
    return hashlib.sha256(password.encode()).hexdigest()


def crear_usuarios_demo():
    """Crear 2 usuarios de demostración con datos completos"""
    
    # Cargar usuarios existentes
    users = {}
    if USERS_PATH.exists():
        try:
            with USERS_PATH.open("r", encoding="utf-8") as f:
                users = json.load(f)
        except:
            pass
    
    # Cargar datos existentes
    all_data = {}
    if DATA_PATH.exists():
        try:
            with DATA_PATH.open("r", encoding="utf-8") as f:
                all_data = json.load(f)
        except:
            pass
    
    # Usuario 1: María González - Perfil Conservador
    email1 = "maria.gonzalez@demo.com"
    password1 = "demo123"
    
    users[email1] = {
        'password': hash_password(password1),
        'created_at': datetime.now().isoformat()
    }
    
    # Datos financieros de María
    hoy = date.today()
    movimientos1 = [
        # Ingresos
        {'fecha': (hoy - timedelta(days=60)).strftime('%Y-%m-%d'), 'tipo': 'Ingreso', 'categoria': 'Otros', 'descripcion': 'Salario mensual', 'monto': 25000.0},
        {'fecha': (hoy - timedelta(days=30)).strftime('%Y-%m-%d'), 'tipo': 'Ingreso', 'categoria': 'Otros', 'descripcion': 'Salario mensual', 'monto': 25000.0},
        {'fecha': hoy.strftime('%Y-%m-%d'), 'tipo': 'Ingreso', 'categoria': 'Otros', 'descripcion': 'Salario mensual', 'monto': 25000.0},
        
        # Gastos - Necesarios
        {'fecha': (hoy - timedelta(days=55)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Vivienda', 'descripcion': 'Renta departamento', 'monto': 8000.0},
        {'fecha': (hoy - timedelta(days=50)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Servicios', 'descripcion': 'Luz, agua, internet', 'monto': 1500.0},
        {'fecha': (hoy - timedelta(days=45)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Alimentación', 'descripcion': 'Supermercado mensual', 'monto': 4000.0},
        {'fecha': (hoy - timedelta(days=40)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Transporte', 'descripcion': 'Gasolina y transporte', 'monto': 2000.0},
        {'fecha': (hoy - timedelta(days=35)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Salud', 'descripcion': 'Seguro médico', 'monto': 1200.0},
        
        # Gastos - Variables
        {'fecha': (hoy - timedelta(days=25)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Entretenimiento', 'descripcion': 'Cine y restaurante', 'monto': 800.0},
        {'fecha': (hoy - timedelta(days=20)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Compras', 'descripcion': 'Ropa y zapatos', 'monto': 1500.0},
        {'fecha': (hoy - timedelta(days=15)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Ahorro', 'descripcion': 'Transferencia a cuenta de ahorro', 'monto': 5000.0},
        {'fecha': (hoy - timedelta(days=10)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Educación', 'descripcion': 'Curso online', 'monto': 2000.0},
        {'fecha': (hoy - timedelta(days=5)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Vivienda', 'descripcion': 'Renta departamento', 'monto': 8000.0},
        {'fecha': (hoy - timedelta(days=3)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Servicios', 'descripcion': 'Luz, agua, internet', 'monto': 1500.0},
        {'fecha': (hoy - timedelta(days=1)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Alimentación', 'descripcion': 'Supermercado', 'monto': 3500.0},
    ]
    
    deudas1 = [
        {
            'tipo': 'Hipoteca',
            'saldo': 850000.0,
            'pago_mensual': 12000.0,
            'tasa': 8.5,
            'fecha': (hoy - timedelta(days=180)).strftime('%Y-%m-%d')
        },
        {
            'tipo': 'Tarjeta de Crédito',
            'saldo': 15000.0,
            'pago_mensual': 3000.0,
            'tasa': 45.0,
            'fecha': (hoy - timedelta(days=90)).strftime('%Y-%m-%d')
        }
    ]
    
    metas1 = [
        {
            'objetivo': 'Fondo de emergencia 6 meses',
            'monto': 150000.0,
            'plazo': 24,
            'aportar': 6250.0,
            'fecha': (hoy - timedelta(days=60)).strftime('%Y-%m-%d')
        },
        {
            'objetivo': 'Vacaciones familiares',
            'monto': 50000.0,
            'plazo': 12,
            'aportar': 4166.67,
            'fecha': (hoy - timedelta(days=30)).strftime('%Y-%m-%d')
        }
    ]
    
    all_data[email1] = {
        'nombre': 'María González',
        'ingresos': 25000.0,
        'perfil': 'Conservador',
        'movimientos': movimientos1,
        'deudas': deudas1,
        'metas': metas1
    }
    
    # Usuario 2: Carlos Ramírez - Perfil Agresivo
    email2 = "carlos.ramirez@demo.com"
    password2 = "demo456"
    
    users[email2] = {
        'password': hash_password(password2),
        'created_at': datetime.now().isoformat()
    }
    
    # Datos financieros de Carlos
    movimientos2 = [
        # Ingresos
        {'fecha': (hoy - timedelta(days=60)).strftime('%Y-%m-%d'), 'tipo': 'Ingreso', 'categoria': 'Otros', 'descripcion': 'Salario mensual', 'monto': 18000.0},
        {'fecha': (hoy - timedelta(days=45)).strftime('%Y-%m-%d'), 'tipo': 'Ingreso', 'categoria': 'Otros', 'descripcion': 'Freelance proyecto', 'monto': 5000.0},
        {'fecha': (hoy - timedelta(days=30)).strftime('%Y-%m-%d'), 'tipo': 'Ingreso', 'categoria': 'Otros', 'descripcion': 'Salario mensual', 'monto': 18000.0},
        {'fecha': (hoy - timedelta(days=15)).strftime('%Y-%m-%d'), 'tipo': 'Ingreso', 'categoria': 'Otros', 'descripcion': 'Venta de consultoría', 'monto': 8000.0},
        {'fecha': hoy.strftime('%Y-%m-%d'), 'tipo': 'Ingreso', 'categoria': 'Otros', 'descripcion': 'Salario mensual', 'monto': 18000.0},
        
        # Gastos - Necesarios
        {'fecha': (hoy - timedelta(days=55)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Vivienda', 'descripcion': 'Renta', 'monto': 6000.0},
        {'fecha': (hoy - timedelta(days=50)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Servicios', 'descripcion': 'Servicios básicos', 'monto': 1200.0},
        {'fecha': (hoy - timedelta(days=45)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Alimentación', 'descripcion': 'Supermercado', 'monto': 3000.0},
        {'fecha': (hoy - timedelta(days=40)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Transporte', 'descripcion': 'Gasolina', 'monto': 1500.0},
        {'fecha': (hoy - timedelta(days=35)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Tecnología', 'descripcion': 'Laptop nueva', 'monto': 25000.0},
        {'fecha': (hoy - timedelta(days=30)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Vivienda', 'descripcion': 'Renta', 'monto': 6000.0},
        {'fecha': (hoy - timedelta(days=25)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Entretenimiento', 'descripcion': 'Videojuegos y streaming', 'monto': 1200.0},
        {'fecha': (hoy - timedelta(days=20)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Viajes', 'descripcion': 'Viaje de fin de semana', 'monto': 5000.0},
        {'fecha': (hoy - timedelta(days=15)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Compras', 'descripcion': 'Electrónica', 'monto': 3500.0},
        {'fecha': (hoy - timedelta(days=10)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Alimentación', 'descripcion': 'Restaurantes', 'monto': 2500.0},
        {'fecha': (hoy - timedelta(days=5)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Vivienda', 'descripcion': 'Renta', 'monto': 6000.0},
        {'fecha': (hoy - timedelta(days=2)).strftime('%Y-%m-%d'), 'tipo': 'Gasto', 'categoria': 'Servicios', 'descripcion': 'Servicios básicos', 'monto': 1200.0},
    ]
    
    deudas2 = [
        {
            'tipo': 'Préstamo Personal',
            'saldo': 35000.0,
            'pago_mensual': 4500.0,
            'tasa': 28.0,
            'fecha': (hoy - timedelta(days=120)).strftime('%Y-%m-%d')
        },
        {
            'tipo': 'Tarjeta de Crédito',
            'saldo': 25000.0,
            'pago_mensual': 5000.0,
            'tasa': 50.0,
            'fecha': (hoy - timedelta(days=60)).strftime('%Y-%m-%d')
        }
    ]
    
    metas2 = [
        {
            'objetivo': 'Inversión en acciones',
            'monto': 100000.0,
            'plazo': 18,
            'aportar': 5555.56,
            'fecha': (hoy - timedelta(days=45)).strftime('%Y-%m-%d')
        }
    ]
    
    all_data[email2] = {
        'nombre': 'Carlos Ramírez',
        'ingresos': 18000.0,
        'perfil': 'Agresivo',
        'movimientos': movimientos2,
        'deudas': deudas2,
        'metas': metas2
    }
    
    # Guardar usuarios
    with USERS_PATH.open("w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)
    
    # Guardar datos
    with DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
    
    print("=" * 60)
    print("USUARIOS DE DEMOSTRACIÓN CREADOS EXITOSAMENTE")
    print("=" * 60)
    print("\n📧 USUARIO 1 - Perfil Conservador:")
    print(f"   Email: {email1}")
    print(f"   Contraseña: {password1}")
    print(f"   Nombre: María González")
    print(f"   Ingresos: $25,000/mes")
    print(f"   Movimientos: {len(movimientos1)} registros")
    print(f"   Deudas: {len(deudas1)} registros")
    print(f"   Metas: {len(metas1)} registros")
    
    print("\n📧 USUARIO 2 - Perfil Agresivo:")
    print(f"   Email: {email2}")
    print(f"   Contraseña: {password2}")
    print(f"   Nombre: Carlos Ramírez")
    print(f"   Ingresos: $18,000/mes")
    print(f"   Movimientos: {len(movimientos2)} registros")
    print(f"   Deudas: {len(deudas2)} registros")
    print(f"   Metas: {len(metas2)} registros")
    
    print("\n" + "=" * 60)
    print("✅ Usa estas credenciales para iniciar sesión y ver los datos")
    print("=" * 60)


if __name__ == "__main__":
    crear_usuarios_demo()





