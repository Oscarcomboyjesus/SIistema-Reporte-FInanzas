#!/bin/bash
# Script de instalación de Apache Superset

echo "🚀 INSTALANDO APACHE SUPERSET..."

# Instalar Python y dependencias
sudo apt install python3 python3-pip python3-venv python3-dev -y

# Crear entorno virtual
python3 -m venv superset_env
source superset_env/bin/activate

# Instalar Superset
pip install apache-superset

# Instalar dependencias adicionales
pip install psycopg2-binary mysqlclient

# Inicializar Superset
superset db upgrade
superset fab create-admin
superset init

# Crear script de inicio
cat > ~/start_superset.sh << 'EOF'
#!/bin/bash
source ~/superset_env/bin/activate
superset run -h 0.0.0.0 -p 8088
EOF

chmod +x ~/start_superset.sh

echo "✅ Apache Superset instalado"
echo "🔗 Iniciar: ~/start_superset.sh"
echo "🌐 Web UI: http://localhost:8088"










