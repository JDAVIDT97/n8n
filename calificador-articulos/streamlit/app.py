"""
Calificador de Artículos Académicos - Frontend
Aplicación Streamlit para evaluar introducciones de artículos de investigación
"""

import streamlit as st
import requests
import json
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import pandas as pd
import PyPDF2
import docx
import io

# ===== CONFIGURACIÓN DE LA PÁGINA =====
st.set_page_config(
    page_title="Calificador de Artículos Académicos",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===== ESTILOS CSS PERSONALIZADOS =====
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #667eea;
        margin: 1rem 0;
    }
    .criterio-excelente {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    .criterio-bueno {
        background-color: #d1ecf1;
        border-left: 5px solid #17a2b8;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    .criterio-regular {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    .criterio-deficiente {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        padding: 1rem;
        border-radius: 5px;
        margin: 0.5rem 0;
    }
    .stButton>button {
        background-color: #667eea;
        color: white;
        font-weight: bold;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        border: none;
    }
    .stButton>button:hover {
        background-color: #764ba2;
    }
</style>
""", unsafe_allow_html=True)

# ===== CONFIGURACIÓN =====
if 'n8n_webhook_url' not in st.session_state:
    st.session_state.n8n_webhook_url = ""

# ===== FUNCIONES AUXILIARES =====

def extraer_texto_pdf(file):
    """Extrae texto de un archivo PDF"""
    try:
        pdf_reader = PyPDF2.PdfReader(file)
        texto = ""
        for page in pdf_reader.pages:
            texto += page.extract_text()
        return texto
    except Exception as e:
        st.error(f"Error al leer PDF: {e}")
        return None

def extraer_texto_docx(file):
    """Extrae texto de un archivo DOCX"""
    try:
        doc = docx.Document(file)
        texto = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return texto
    except Exception as e:
        st.error(f"Error al leer DOCX: {e}")
        return None

def obtener_color_nivel(nivel):
    """Retorna el color según el nivel de calificación"""
    colores = {
        "EXCELENTE": "#28a745",
        "BUENO": "#17a2b8",
        "REGULAR": "#ffc107",
        "DEFICIENTE": "#dc3545"
    }
    return colores.get(nivel, "#6c757d")

def crear_gauge_chart(valor, max_valor, titulo):
    """Crea un gráfico tipo gauge para mostrar la calificación"""
    porcentaje = (valor / max_valor) * 100

    # Determinar color
    if porcentaje >= 90:
        color = "#28a745"
    elif porcentaje >= 75:
        color = "#17a2b8"
    elif porcentaje >= 55:
        color = "#ffc107"
    else:
        color = "#dc3545"

    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = valor,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': titulo, 'font': {'size': 20}},
        delta = {'reference': max_valor * 0.75},
        gauge = {
            'axis': {'range': [None, max_valor], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, max_valor * 0.55], 'color': '#ffebee'},
                {'range': [max_valor * 0.55, max_valor * 0.75], 'color': '#fff9e6'},
                {'range': [max_valor * 0.75, max_valor], 'color': '#e8f5e9'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_valor * 0.90
            }
        }
    ))

    fig.update_layout(height=300, margin=dict(l=20, r=20, t=60, b=20))
    return fig

def crear_grafico_barras_criterios(criterios):
    """Crea un gráfico de barras horizontal con los criterios"""
    nombres = [f"C{c['numero']}: {c['nombre'][:20]}..." if len(c['nombre']) > 20 else f"C{c['numero']}: {c['nombre']}" for c in criterios]
    valores = [c['puntos_obtenidos'] for c in criterios]
    maximos = [c['puntos_max'] for c in criterios]
    colores = [obtener_color_nivel(c['nivel']) for c in criterios]

    fig = go.Figure()

    # Barras de puntos obtenidos
    fig.add_trace(go.Bar(
        y=nombres,
        x=valores,
        orientation='h',
        marker=dict(color=colores),
        text=[f"{v}/{m}" for v, m in zip(valores, maximos)],
        textposition='auto',
        name='Puntos obtenidos'
    ))

    # Líneas de referencia para puntos máximos
    for i, max_val in enumerate(maximos):
        fig.add_vline(x=max_val, line_dash="dash", line_color="gray", opacity=0.3)

    fig.update_layout(
        title="Calificación por Criterio",
        xaxis_title="Puntos",
        yaxis_title="",
        height=400,
        showlegend=False,
        margin=dict(l=10, r=10, t=40, b=10)
    )

    return fig

def enviar_a_n8n(texto_articulo, webhook_url):
    """Envía el texto al webhook de n8n y retorna la respuesta"""
    try:
        payload = {
            "texto_articulo": texto_articulo
        }

        response = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60
        )

        if response.status_code == 200:
            return True, response.json()
        else:
            return False, f"Error HTTP {response.status_code}: {response.text}"

    except requests.exceptions.Timeout:
        return False, "Timeout: La evaluación tardó demasiado tiempo (>60s)"
    except requests.exceptions.ConnectionError:
        return False, "Error de conexión: No se pudo conectar con el servidor n8n"
    except Exception as e:
        return False, f"Error inesperado: {str(e)}"

def mostrar_resultado(resultado):
    """Muestra los resultados de la evaluación de forma visual"""

    evaluacion = resultado.get('evaluacion', {})
    estadisticas = resultado.get('estadisticas', {})

    # ===== HEADER CON NOTA FINAL =====
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown(f"""
        <div class="metric-card" style="text-align: center;">
            <h1 style="color: {obtener_color_nivel(evaluacion.get('nivel_general', 'REGULAR'))}; font-size: 4rem; margin: 0;">
                {evaluacion.get('nota_final', 0):.2f}
            </h1>
            <h3 style="color: #666; margin: 0;">de {evaluacion.get('nota_maxima', 20)} puntos</h3>
            <h2 style="color: {obtener_color_nivel(evaluacion.get('nivel_general', 'REGULAR'))}; margin-top: 1rem;">
                {evaluacion.get('nivel_general', 'N/A')}
            </h2>
            <p style="color: #888; font-size: 1.2rem;">{evaluacion.get('porcentaje', 0):.1f}%</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ===== GRÁFICOS =====
    col1, col2 = st.columns(2)

    with col1:
        # Gauge de nota final
        fig_gauge = crear_gauge_chart(
            evaluacion.get('nota_final', 0),
            evaluacion.get('nota_maxima', 20),
            "Nota Final"
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    with col2:
        # Gráfico de distribución de niveles
        niveles_data = {
            'Nivel': ['Excelente', 'Bueno', 'Regular', 'Deficiente'],
            'Cantidad': [
                estadisticas.get('criterios_excelentes', 0),
                estadisticas.get('criterios_buenos', 0),
                estadisticas.get('criterios_regulares', 0),
                estadisticas.get('criterios_deficientes', 0)
            ],
            'Color': ['#28a745', '#17a2b8', '#ffc107', '#dc3545']
        }

        fig_pie = px.pie(
            values=niveles_data['Cantidad'],
            names=niveles_data['Nivel'],
            title='Distribución de Niveles por Criterio',
            color_discrete_sequence=niveles_data['Color']
        )
        fig_pie.update_layout(height=300)
        st.plotly_chart(fig_pie, use_container_width=True)

    # ===== GRÁFICO DE BARRAS DE CRITERIOS =====
    st.markdown("### 📊 Desglose por Criterio")
    criterios = evaluacion.get('criterios', [])
    if criterios:
        fig_barras = crear_grafico_barras_criterios(criterios)
        st.plotly_chart(fig_barras, use_container_width=True)

    st.markdown("---")

    # ===== COMENTARIO GENERAL =====
    st.markdown("### 💬 Comentario General")
    st.info(evaluacion.get('comentario_general', 'Sin comentarios'))

    # ===== FORTALEZAS Y ÁREAS DE MEJORA =====
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ✅ Fortalezas")
        fortalezas = evaluacion.get('fortalezas', [])
        if fortalezas:
            for fortaleza in fortalezas:
                st.success(f"• {fortaleza}")
        else:
            st.write("Sin fortalezas específicas identificadas")

    with col2:
        st.markdown("### 🔧 Áreas de Mejora")
        areas_mejora = evaluacion.get('areas_mejora', [])
        if areas_mejora:
            for area in areas_mejora:
                st.warning(f"• {area}")
        else:
            st.write("Sin áreas de mejora específicas identificadas")

    st.markdown("---")

    # ===== DETALLE DE CADA CRITERIO =====
    st.markdown("### 📋 Detalle de Evaluación por Criterio")

    for criterio in criterios:
        nivel = criterio.get('nivel', 'REGULAR')
        clase_css = f"criterio-{nivel.lower()}"

        st.markdown(f"""
        <div class="{clase_css}">
            <h4 style="margin-top: 0;">
                Criterio {criterio.get('numero', '?')}: {criterio.get('nombre', 'Sin nombre')}
            </h4>
            <p style="margin: 0.5rem 0;">
                <strong>Puntuación:</strong> {criterio.get('puntos_obtenidos', 0):.2f} / {criterio.get('puntos_max', 0)} puntos
                <span style="margin-left: 1rem; background-color: {obtener_color_nivel(nivel)}; color: white; padding: 0.2rem 0.8rem; border-radius: 12px; font-weight: bold;">
                    {nivel}
                </span>
            </p>
            <p style="margin-top: 1rem;"><strong>Retroalimentación:</strong></p>
            <p>{criterio.get('feedback', 'Sin retroalimentación')}</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("")

    # ===== METADATOS =====
    with st.expander("ℹ️ Metadatos de la Evaluación"):
        metadata = resultado.get('metadata', {})
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Fecha de evaluación:** {metadata.get('fecha_evaluacion', 'N/A')}")
        with col2:
            st.write(f"**Versión de rúbrica:** {metadata.get('version_rubrica', 'N/A')}")

        st.write("**Estadísticas:**")
        st.json(estadisticas)

# ===== INTERFAZ PRINCIPAL =====

# Header
st.markdown("""
<div class="main-header">
    <h1 style="margin: 0;">📚 Calificador de Artículos Académicos</h1>
    <p style="margin: 0.5rem 0 0 0; font-size: 1.2rem;">
        Evaluación automática de introducciones de artículos de investigación
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar - Configuración
with st.sidebar:
    st.header("⚙️ Configuración")

    webhook_url = st.text_input(
        "URL del Webhook de n8n",
        value=st.session_state.n8n_webhook_url,
        placeholder="https://tu-n8n.com/webhook/calificar-articulo",
        help="URL del webhook de n8n que procesará la evaluación"
    )

    if webhook_url != st.session_state.n8n_webhook_url:
        st.session_state.n8n_webhook_url = webhook_url

    st.markdown("---")

    st.markdown("""
    ### 📖 Instrucciones

    1. **Configura** la URL del webhook de n8n
    2. **Sube** un archivo (PDF/DOCX/TXT) o pega el texto
    3. **Haz clic** en "Evaluar Artículo"
    4. **Revisa** los resultados detallados

    ### 📊 Criterios Evaluados

    1. **Contexto y relevancia** (4 pts)
    2. **Revisión de literatura** (4 pts)
    3. **Identificación del problema** (4 pts)
    4. **Objetivos/preguntas** (4 pts)
    5. **Justificación** (2 pts)
    6. **Estructura y fluidez** (2 pts)

    **Total:** 20 puntos
    """)

# Tabs principales
tab1, tab2, tab3 = st.tabs(["📝 Evaluar Artículo", "📚 Rúbrica Completa", "ℹ️ Acerca de"])

with tab1:
    if not st.session_state.n8n_webhook_url:
        st.warning("⚠️ Por favor, configura la URL del webhook de n8n en la barra lateral antes de continuar.")
    else:
        st.markdown("### 📄 Ingresa el texto de la introducción")

        # Opciones de entrada
        metodo_entrada = st.radio(
            "Selecciona el método de entrada:",
            ["Pegar texto", "Subir archivo"],
            horizontal=True
        )

        texto_articulo = ""

        if metodo_entrada == "Pegar texto":
            texto_articulo = st.text_area(
                "Texto de la introducción:",
                height=300,
                placeholder="Pega aquí el texto de la introducción de tu artículo de investigación...",
                help="Escribe o pega la introducción completa de tu artículo"
            )

        else:  # Subir archivo
            archivo_subido = st.file_uploader(
                "Sube tu archivo",
                type=['txt', 'pdf', 'docx'],
                help="Formatos soportados: TXT, PDF, DOCX"
            )

            if archivo_subido is not None:
                # Determinar tipo de archivo y extraer texto
                if archivo_subido.name.endswith('.txt'):
                    texto_articulo = archivo_subido.read().decode('utf-8')
                elif archivo_subido.name.endswith('.pdf'):
                    texto_articulo = extraer_texto_pdf(archivo_subido)
                elif archivo_subido.name.endswith('.docx'):
                    texto_articulo = extraer_texto_docx(archivo_subido)

                if texto_articulo:
                    st.success(f"✅ Archivo '{archivo_subido.name}' cargado correctamente")
                    with st.expander("Ver texto extraído"):
                        st.text_area("Texto:", texto_articulo, height=200, disabled=True)

        # Información del texto
        if texto_articulo:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Caracteres", len(texto_articulo))
            with col2:
                palabras = len(texto_articulo.split())
                st.metric("Palabras", palabras)
            with col3:
                parrafos = len([p for p in texto_articulo.split('\n\n') if p.strip()])
                st.metric("Párrafos estimados", parrafos)

        # Botón de evaluación
        st.markdown("")
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            evaluar_btn = st.button(
                "🚀 Evaluar Artículo",
                type="primary",
                use_container_width=True,
                disabled=not texto_articulo or len(texto_articulo.strip()) < 100
            )

        if len(texto_articulo.strip()) > 0 and len(texto_articulo.strip()) < 100:
            st.warning("⚠️ El texto debe tener al menos 100 caracteres para ser evaluado")

        # Procesar evaluación
        if evaluar_btn:
            with st.spinner("🔄 Evaluando tu artículo... Esto puede tomar unos segundos..."):
                exito, resultado = enviar_a_n8n(texto_articulo, st.session_state.n8n_webhook_url)

            if exito:
                st.success("✅ ¡Evaluación completada!")
                st.markdown("---")
                mostrar_resultado(resultado)

                # Botón para descargar resultados
                resultado_json = json.dumps(resultado, indent=2, ensure_ascii=False)
                st.download_button(
                    label="📥 Descargar Resultados (JSON)",
                    data=resultado_json,
                    file_name=f"evaluacion_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            else:
                st.error(f"❌ Error en la evaluación: {resultado}")

with tab2:
    st.markdown("## 📚 Rúbrica Completa de Evaluación")

    st.markdown("""
    ### Criterios de Evaluación (Total: 20 puntos)
    """)

    # Crear tabla de rúbrica
    rubrica_data = {
        "Criterio": [
            "1. Contexto y relevancia",
            "2. Revisión de literatura",
            "3. Identificación del problema/hueco",
            "4. Objetivos/preguntas",
            "5. Justificación y contribución",
            "6. Estructura y fluidez"
        ],
        "Puntos Máximos": [4, 4, 4, 4, 2, 2],
        "Excelente": [
            "Establece perfectamente el contexto general y la importancia del tema",
            "Revisión exhaustiva y crítica de literatura clave",
            "Identifica claramente el vacío en el conocimiento",
            "Objetivos claros, específicos, medibles y alineados",
            "Justificación sólida de contribuciones teóricas/prácticas",
            "Estructura lógica en 'embudo'. Transiciones excelentes"
        ]
    }

    df_rubrica = pd.DataFrame(rubrica_data)
    st.dataframe(df_rubrica, use_container_width=True, hide_index=True)

    st.markdown("""
    ---
    ### 📊 Escala de Calificación

    | Rango | Nivel | Descripción |
    |-------|-------|-------------|
    | 18-20 pts | 🟢 EXCELENTE | Supera las expectativas en todos los criterios |
    | 15-17 pts | 🔵 BUENO | Cumple con la mayoría de criterios adecuadamente |
    | 11-14 pts | 🟡 REGULAR | Cumple parcialmente, necesita mejoras |
    | 0-10 pts | 🔴 DEFICIENTE | No cumple con los estándares mínimos |

    ---
    ### 💡 Consejos para una Introducción Excelente

    ✅ **Contexto:** Comienza desde lo general hacia lo específico (estructura de embudo)

    ✅ **Literatura:** Cita fuentes relevantes y actuales. No solo enumeres, sintetiza críticamente

    ✅ **Problema:** Define claramente qué vacío llenarás en el conocimiento existente

    ✅ **Objetivos:** Usa verbos de acción medibles (analizar, evaluar, comparar, etc.)

    ✅ **Justificación:** Explica el "por qué" y el impacto potencial de tu investigación

    ✅ **Fluidez:** Usa conectores lógicos y mantén coherencia entre párrafos
    """)

with tab3:
    st.markdown("## ℹ️ Acerca del Sistema")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### 🎯 Objetivo

        Este sistema automatiza la evaluación de introducciones de artículos de investigación
        utilizando criterios académicos estandarizados y procesamiento de lenguaje natural mediante IA.

        ### 🛠️ Tecnologías

        - **Frontend:** Streamlit
        - **Backend:** n8n (workflow automation)
        - **IA:** OpenAI GPT-4 / Claude
        - **Visualización:** Plotly
        - **Procesamiento:** Python, PyPDF2, python-docx
        """)

    with col2:
        st.markdown("""
        ### ✨ Características

        ✅ Evaluación automática basada en rúbrica académica

        ✅ Soporte para múltiples formatos (TXT, PDF, DOCX)

        ✅ Visualizaciones interactivas de resultados

        ✅ Retroalimentación detallada por criterio

        ✅ Exportación de resultados en JSON

        ✅ Interfaz intuitiva y responsive
        """)

    st.markdown("---")

    st.markdown("""
    ### 🚀 Cómo Funciona

    1. **El usuario** sube o pega el texto de su introducción
    2. **Streamlit** envía el texto al webhook de n8n
    3. **n8n** prepara el prompt con la rúbrica y envía a la IA
    4. **La IA** analiza el texto según los 6 criterios establecidos
    5. **n8n** procesa y estructura la respuesta
    6. **Streamlit** visualiza los resultados de forma interactiva

    ### 📝 Versión

    **v1.0.0** - Enero 2025

    ### 🔒 Privacidad

    - Los textos son procesados temporalmente y no se almacenan permanentemente
    - La evaluación se realiza mediante IA con fines educativos
    - Se recomienda no enviar información sensible o confidencial
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; padding: 2rem 0;">
    <p>Sistema de Calificación de Artículos Académicos | Desarrollado con ❤️ usando Streamlit + n8n</p>
</div>
""", unsafe_allow_html=True)
