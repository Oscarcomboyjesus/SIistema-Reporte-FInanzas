#!/bin/bash
# Script para configurar workspace sin permisos de administrador

echo "🚀 CONFIGURANDO WORKSPACE DEL PROYECTO BI..."

# Crear directorios de trabajo
echo "📁 Creando directorios de trabajo..."
mkdir -p ~/knime_workspace
mkdir -p ~/kylin_workspace
mkdir -p ~/superset_workspace

# Configurar variables de entorno
echo "⚙️ Configurando variables de entorno..."
cat >> ~/.bashrc << 'EOF'

# Variables para Proyecto BI Financiero
export KNIME_HOME=~/knime_workspace/knime
export KYLIN_HOME=~/kylin_workspace/kylin
export PATH=$PATH:$KNIME_HOME:$KYLIN_HOME/bin

# Aliases útiles
alias start-knime='~/knime_workspace/start_knime.sh'
alias start-kylin='~/kylin_workspace/start_kylin.sh'
alias start-superset='~/start_superset.sh'
alias test-bi='python3 ~/Escritorio/PROYECTO\ MARIO/07_test_integration.py'
EOF

# Crear scripts de inicio
echo "🔧 Creando scripts de inicio..."

# Script para KNIME
cat > ~/knime_workspace/start_knime.sh << 'EOF'
#!/bin/bash
cd ~/knime_workspace/knime
./knime
EOF
chmod +x ~/knime_workspace/start_knime.sh

# Script para Kylin
cat > ~/kylin_workspace/start_kylin.sh << 'EOF'
#!/bin/bash
cd ~/kylin_workspace/kylin
./bin/kylin.sh start
EOF
chmod +x ~/kylin_workspace/start_kylin.sh

# Script para Superset
cat > ~/start_superset.sh << 'EOF'
#!/bin/bash
source ~/superset_env/bin/activate
superset run -h 0.0.0.0 -p 8088
EOF
chmod +x ~/start_superset.sh

# Crear archivo de configuración de MySQL
echo "📝 Creando archivo de configuración..."
cat > ~/.my.cnf << 'EOF'
[client]
user=bi_user
password=bi_password_2024
database=financial_bi
host=localhost
EOF

echo "✅ Workspace configurado correctamente"
echo "📋 Próximos pasos:"
echo "   1. Ejecutar: sudo ./install_system.sh"
echo "   2. Crear esquema: mysql -u root -p < 02_create_database_schema.sql"
echo "   3. Instalar KNIME: ./03_install_knime.sh"
echo "   4. Instalar Kylin: ./04_install_kylin.sh"
echo "   5. Instalar Superset: ./05_install_superset.sh"
echo "   6. Generar datos: python3 06_create_sample_data.py"
echo "   7. Probar sistema: python3 07_test_integration.py"










