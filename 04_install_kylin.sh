#!/bin/bash
# Script de instalación de Apache Kylin

echo "🚀 INSTALANDO APACHE KYLIN..."

# Instalar dependencias
sudo apt install hadoop hbase spark -y

# Crear directorio para Kylin
mkdir -p ~/kylin_workspace
cd ~/kylin_workspace

# Descargar Apache Kylin
wget https://downloads.apache.org/kylin/apache-kylin-4.0.0/apache-kylin-4.0.0-bin.tar.gz

# Extraer Kylin
tar -xzf apache-kylin-4.0.0-bin.tar.gz
ln -s apache-kylin-4.0.0-bin kylin

# Configurar variables
echo 'export KYLIN_HOME=~/kylin_workspace/kylin' >> ~/.bashrc
echo 'export PATH=$PATH:$KYLIN_HOME/bin' >> ~/.bashrc
source ~/.bashrc

# Crear script de inicio
cat > ~/kylin_workspace/start_kylin.sh << 'EOF'
#!/bin/bash
cd ~/kylin_workspace/kylin
./bin/kylin.sh start
EOF

chmod +x ~/kylin_workspace/start_kylin.sh

echo "✅ Apache Kylin instalado"
echo "🔗 Iniciar: ~/kylin_workspace/start_kylin.sh"
echo "🌐 Web UI: http://localhost:7070"










