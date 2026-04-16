#!/bin/bash
# Script de instalación de MySQL para el proyecto BI

echo "🚀 INSTALANDO MYSQL PARA PROYECTO BI..."

# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar MySQL
sudo apt install mysql-server mysql-client -y

# Configurar MySQL
sudo mysql_secure_installation

# Crear base de datos para el proyecto
echo "📊 Creando base de datos del proyecto..."
mysql -u root -p << EOF
CREATE DATABASE IF NOT EXISTS financial_bi;
CREATE USER IF NOT EXISTS 'bi_user'@'localhost' IDENTIFIED BY 'bi_password_2024';
GRANT ALL PRIVILEGES ON financial_bi.* TO 'bi_user'@'localhost';
FLUSH PRIVILEGES;
SHOW DATABASES;
EOF

echo "✅ MySQL instalado y configurado correctamente"
echo "🔗 Conexión: mysql -u bi_user -p financial_bi"








