#!/bin/bash
# Script completo para instalar todo el sistema BI de una vez

echo "🚀 INSTALANDO SISTEMA COMPLETO DE BI FINANCIERO..."
echo "=================================================="

# Función para verificar si un comando existe
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Función para instalar paquetes
install_package() {
    local package=$1
    echo "📦 Instalando $package..."
    if command_exists apt; then
        sudo apt install -y $package
    elif command_exists yum; then
        sudo yum install -y $package
    elif command_exists dnf; then
        sudo dnf install -y $package
    else
        echo "❌ No se encontró gestor de paquetes compatible"
        return 1
    fi
}

# 1. ACTUALIZAR SISTEMA
echo "🔄 Actualizando sistema..."
sudo apt update && sudo apt upgrade -y

# 2. INSTALAR MYSQL
echo "🗄️ Instalando MySQL..."
install_package mysql-server
install_package mysql-client

# Configurar MySQL
echo "⚙️ Configurando MySQL..."
sudo systemctl start mysql
sudo systemctl enable mysql

# Crear base de datos
echo "📊 Creando base de datos del proyecto..."
sudo mysql -e "CREATE DATABASE IF NOT EXISTS financial_bi;"
sudo mysql -e "CREATE USER IF NOT EXISTS 'bi_user'@'localhost' IDENTIFIED BY 'bi_password_2024';"
sudo mysql -e "GRANT ALL PRIVILEGES ON financial_bi.* TO 'bi_user'@'localhost';"
sudo mysql -e "FLUSH PRIVILEGES;"

# 3. INSTALAR JAVA (para KNIME)
echo "☕ Instalando Java..."
install_package openjdk-11-jdk

# 4. INSTALAR PYTHON Y DEPENDENCIAS
echo "🐍 Instalando Python y dependencias..."
install_package python3
install_package python3-pip
install_package python3-venv
install_package python3-dev
install_package libmysqlclient-dev
install_package pkg-config

# 5. INSTALAR DEPENDENCIAS PARA SUPERSET
echo "📊 Instalando dependencias de Superset..."
install_package build-essential
install_package libssl-dev
install_package libffi-dev
install_package python3-dev

# 6. INSTALAR DEPENDENCIAS PARA KYLIN
echo "🔧 Instalando dependencias de Kylin..."
install_package hadoop
install_package hbase
install_package spark

# 7. CREAR ENTORNO VIRTUAL PARA PYTHON
echo "🐍 Creando entorno virtual..."
python3 -m venv bi_env
source bi_env/bin/activate
pip install mysql-connector-python requests apache-superset

# 8. CONFIGURAR MYSQL
echo "⚙️ Configurando MySQL..."
sudo mysql -e "ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'root_password';"
sudo mysql -e "FLUSH PRIVILEGES;"

# 9. CREAR ESQUEMA DE BASE DE DATOS
echo "📊 Creando esquema de base de datos..."
mysql -u root -proot_password < 02_create_database_schema.sql

# 10. INSTALAR KNIME
echo "🔬 Instalando KNIME..."
cd ~/knime_workspace
wget https://download.knime.org/analytics-platform/4.7/knime_4.7.0.linux.gtk.x86_64.tar.gz
tar -xzf knime_4.7.0.linux.gtk.x86_64.tar.gz
ln -s knime_4.7.0 knime

# 11. INSTALAR APACHE KYLIN
echo "🔧 Instalando Apache Kylin..."
cd ~/kylin_workspace
wget https://downloads.apache.org/kylin/apache-kylin-4.0.0/apache-kylin-4.0.0-bin.tar.gz
tar -xzf apache-kylin-4.0.0-bin.tar.gz
ln -s apache-kylin-4.0.0-bin kylin

# 12. CONFIGURAR APACHE SUPERSET
echo "📊 Configurando Apache Superset..."
source ~/bi_env/bin/activate
superset db upgrade
superset fab create-admin --username admin --firstname Admin --lastname User --email admin@example.com --password admin
superset init

# 13. GENERAR DATOS DE MUESTRA
echo "📊 Generando datos de muestra..."
cd "/home/oscardjc/Escritorio/PROYECTO MARIO"
source bi_env/bin/activate
python3 06_create_sample_data.py

# 14. PROBAR SISTEMA
echo "🧪 Probando sistema..."
python3 07_test_integration.py

# 15. CREAR SCRIPTS DE INICIO
echo "🔧 Creando scripts de inicio..."

# Script para MySQL
cat > ~/start_mysql.sh << 'EOF'
#!/bin/bash
sudo systemctl start mysql
echo "✅ MySQL iniciado"
EOF
chmod +x ~/start_mysql.sh

# Script para KNIME
cat > ~/start_knime.sh << 'EOF'
#!/bin/bash
cd ~/knime_workspace/knime
./knime
EOF
chmod +x ~/start_knime.sh

# Script para Kylin
cat > ~/start_kylin.sh << 'EOF'
#!/bin/bash
cd ~/kylin_workspace/kylin
./bin/kylin.sh start
echo "✅ Kylin iniciado en http://localhost:7070"
EOF
chmod +x ~/start_kylin.sh

# Script para Superset
cat > ~/start_superset.sh << 'EOF'
#!/bin/bash
source ~/bi_env/bin/activate
superset run -h 0.0.0.0 -p 8088
EOF
chmod +x ~/start_superset.sh

# Script para iniciar todo
cat > ~/start_all.sh << 'EOF'
#!/bin/bash
echo "🚀 Iniciando sistema BI completo..."

echo "📊 Iniciando MySQL..."
sudo systemctl start mysql

echo "🔬 Iniciando KNIME..."
cd ~/knime_workspace/knime
./knime &

echo "🔧 Iniciando Kylin..."
cd ~/kylin_workspace/kylin
./bin/kylin.sh start

echo "📊 Iniciando Superset..."
source ~/bi_env/bin/activate
superset run -h 0.0.0.0 -p 8088 &

echo "✅ Sistema BI iniciado completamente"
echo "🌐 Accesos:"
echo "   - Kylin: http://localhost:7070"
echo "   - Superset: http://localhost:8088"
echo "   - MySQL: mysql -u bi_user -p financial_bi"
EOF
chmod +x ~/start_all.sh

echo ""
echo "🎉 ¡INSTALACIÓN COMPLETADA!"
echo "=========================="
echo ""
echo "📋 Para usar el sistema:"
echo "   1. Iniciar todo: ~/start_all.sh"
echo "   2. O iniciar individualmente:"
echo "      - MySQL: ~/start_mysql.sh"
echo "      - KNIME: ~/start_knime.sh"
echo "      - Kylin: ~/start_kylin.sh"
echo "      - Superset: ~/start_superset.sh"
echo ""
echo "🌐 Accesos web:"
echo "   - Kylin: http://localhost:7070"
echo "   - Superset: http://localhost:8088"
echo ""
echo "🔗 Conexión MySQL:"
echo "   mysql -u bi_user -p financial_bi"
echo "   (contraseña: bi_password_2024)"
echo ""
echo "✅ ¡Sistema listo para usar!"










