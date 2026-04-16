#!/bin/bash
# Script de instalación de KNIME para el proyecto BI

echo "🚀 INSTALANDO KNIME PARA PROYECTO BI..."

# Instalar Java 11 (requerido para KNIME)
sudo apt install openjdk-11-jdk -y

# Verificar instalación de Java
java -version

# Crear directorio para KNIME
mkdir -p ~/knime_workspace
cd ~/knime_workspace

# Descargar KNIME Analytics Platform
echo "📥 Descargando KNIME Analytics Platform..."
wget https://download.knime.org/analytics-platform/4.7/knime_4.7.0.linux.gtk.x86_64.tar.gz

# Extraer KNIME
echo "📦 Extrayendo KNIME..."
tar -xzf knime_4.7.0.linux.gtk.x86_64.tar.gz

# Crear enlace simbólico
ln -s knime_4.7.0 knime

# Configurar variables de entorno
echo "⚙️ Configurando variables de entorno..."
echo 'export KNIME_HOME=~/knime_workspace/knime' >> ~/.bashrc
echo 'export PATH=$PATH:$KNIME_HOME' >> ~/.bashrc
source ~/.bashrc

# Crear directorio de workflows del proyecto
mkdir -p ~/knime_workspace/financial_bi_workflows

# Crear script de inicio
cat > ~/knime_workspace/start_knime.sh << 'EOF'
#!/bin/bash
cd ~/knime_workspace/knime
./knime
EOF

chmod +x ~/knime_workspace/start_knime.sh

echo "✅ KNIME instalado correctamente"
echo "🔗 Iniciar KNIME: ~/knime_workspace/start_knime.sh"
echo "📁 Workspace: ~/knime_workspace/financial_bi_workflows"










