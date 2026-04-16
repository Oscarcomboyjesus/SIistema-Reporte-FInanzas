#!/bin/bash
# Script completo de instalación del sistema BI
# Ejecutar con: sudo ./install_system.sh

echo "🚀 INSTALANDO SISTEMA COMPLETO DE BI FINANCIERO..."

# Actualizar sistema
echo "📦 Actualizando sistema..."
apt update && apt upgrade -y

# Instalar MySQL
echo "🗄️ Instalando MySQL..."
apt install mysql-server mysql-client -y

# Configurar MySQL
echo "⚙️ Configurando MySQL..."
mysql_secure_installation

# Crear base de datos del proyecto
echo "📊 Creando base de datos del proyecto..."
mysql -u root -p << 'EOF'
CREATE DATABASE IF NOT EXISTS financial_bi;
CREATE USER IF NOT EXISTS 'bi_user'@'localhost' IDENTIFIED BY 'bi_password_2024';
GRANT ALL PRIVILEGES ON financial_bi.* TO 'bi_user'@'localhost';
FLUSH PRIVILEGES;
SHOW DATABASES;
EOF

# Instalar Java (requerido para KNIME)
echo "☕ Instalando Java..."
apt install openjdk-11-jdk -y

# Instalar Python y dependencias
echo "🐍 Instalando Python..."
apt install python3 python3-pip python3-venv python3-dev -y

# Instalar dependencias para Superset
echo "📊 Instalando dependencias de Superset..."
apt install libmysqlclient-dev pkg-config -y

# Instalar dependencias para Kylin
echo "🔧 Instalando dependencias de Kylin..."
apt install hadoop hbase spark -y

echo "✅ Instalación base completada"
echo "🔗 Próximos pasos:"
echo "   1. mysql -u root -p < 02_create_database_schema.sql"
echo "   2. ./03_install_knime.sh"
echo "   3. ./04_install_kylin.sh"
echo "   4. ./05_install_superset.sh"
echo "   5. python3 06_create_sample_data.py"
echo "   6. python3 07_test_integration.py"










