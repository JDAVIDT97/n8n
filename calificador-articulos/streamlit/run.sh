#!/bin/bash

# Script de ejecución rápida para el Calificador de Artículos

echo "🚀 Iniciando Calificador de Artículos Académicos..."
echo ""

# Verificar si existe el entorno virtual
if [ ! -d "venv" ]; then
    echo "📦 Creando entorno virtual..."
    python3 -m venv venv
fi

# Activar entorno virtual
echo "✅ Activando entorno virtual..."
source venv/bin/activate

# Instalar dependencias
echo "📚 Instalando dependencias..."
pip install -q -r requirements.txt

echo ""
echo "🌐 Iniciando aplicación Streamlit..."
echo "📍 La aplicación se abrirá en: http://localhost:8501"
echo ""
echo "Presiona Ctrl+C para detener la aplicación"
echo ""

# Ejecutar Streamlit
streamlit run app.py
