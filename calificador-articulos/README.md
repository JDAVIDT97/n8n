# 📚 Sistema de Calificación de Artículos Académicos

Sistema automatizado para evaluar introducciones de artículos de investigación basado en una rúbrica académica estandarizada. Utiliza **n8n** para el backend y **Streamlit** para el frontend.

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Arquitectura](#-arquitectura)
- [Requisitos Previos](#-requisitos-previos)
- [Instalación](#-instalación)
- [Configuración](#-configuración)
- [Uso](#-uso)
- [Rúbrica de Evaluación](#-rúbrica-de-evaluación)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Troubleshooting](#-troubleshooting)
- [Contribuir](#-contribuir)

---

## ✨ Características

✅ **Evaluación automática** de introducciones usando IA (GPT-4 / Claude)
✅ **Interfaz intuitiva** con Streamlit
✅ **Múltiples formatos** soportados: TXT, PDF, DOCX
✅ **Visualizaciones interactivas** con gráficos Plotly
✅ **Retroalimentación detallada** por cada criterio
✅ **Exportación de resultados** en JSON
✅ **Rúbrica académica** de 6 criterios (0-20 puntos)

---

## 🏗️ Arquitectura

```
┌─────────────┐          ┌──────────────┐          ┌─────────────┐
│             │          │              │          │             │
│  Streamlit  │ ────────▶│     n8n      │ ────────▶│   OpenAI    │
│  (Frontend) │  HTTP    │  (Backend)   │   API    │     GPT     │
│             │          │   Workflow   │          │             │
└─────────────┘          └──────────────┘          └─────────────┘
      ▲                         │
      │                         │
      └─────────────────────────┘
            Respuesta JSON
```

### Flujo de Trabajo

1. **Usuario** sube o pega el texto en Streamlit
2. **Streamlit** envía POST al webhook de n8n
3. **n8n** prepara el prompt con la rúbrica
4. **n8n** envía a OpenAI/Claude para análisis
5. **IA** evalúa el texto según los 6 criterios
6. **n8n** procesa y estructura la respuesta
7. **Streamlit** recibe y visualiza los resultados

---

## 📦 Requisitos Previos

### Software Necesario

- **Python 3.8+** ([Descargar](https://www.python.org/downloads/))
- **n8n** instalado y en ejecución ([Documentación](https://docs.n8n.io/))
- **API Key** de OpenAI o Anthropic Claude

### Conocimientos Recomendados

- Conceptos básicos de APIs REST
- Uso básico de terminal/línea de comandos
- (Opcional) Conocimientos de Docker si usas n8n con Docker

---

## 🚀 Instalación

### 1. Clonar o Descargar el Proyecto

```bash
# Si tienes el proyecto en Git
git clone <url-del-repositorio>
cd calificador-articulos

# O simplemente navega al directorio donde descargaste los archivos
cd calificador-articulos
```

### 2. Configurar n8n (Backend)

#### Opción A: n8n Cloud

1. Ve a [n8n.cloud](https://n8n.cloud) e inicia sesión
2. Crea una nueva credencial para OpenAI:
   - Sidebar → Credentials → Add Credential
   - Busca "OpenAI"
   - Pega tu API Key de OpenAI
   - Guarda con el nombre "OpenAI API"

3. Importar el workflow:
   - Sidebar → Workflows → Add Workflow
   - Click en "..." (menú) → Import from File
   - Selecciona: `n8n/workflow-calificador-articulos.json`
   - Click en "Import"

4. Configurar el nodo de OpenAI:
   - Abre el nodo "Analizar con IA"
   - En "Credentials", selecciona "OpenAI API"
   - Verifica que el modelo sea `gpt-4o-mini` (o el que prefieras)
   - Guarda el workflow

5. Activar el workflow:
   - Click en el toggle "Active" en la esquina superior derecha
   - Copia la URL del webhook (aparece en el nodo "Webhook - Recibir Artículo")
   - Ejemplo: `https://tu-instancia.app.n8n.cloud/webhook/calificar-articulo`

#### Opción B: n8n Self-Hosted (Docker)

```bash
# Levantar n8n con Docker
docker run -it --rm \
  --name n8n \
  -p 5678:5678 \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n

# Accede a http://localhost:5678
# Sigue los pasos de configuración de Opción A
```

#### Opción C: n8n con npm

```bash
npm install -g n8n
n8n start

# Accede a http://localhost:5678
# Sigue los pasos de configuración de Opción A
```

### 3. Configurar Streamlit (Frontend)

```bash
# Navega al directorio de Streamlit
cd streamlit

# Crea un entorno virtual (recomendado)
python3 -m venv venv

# Activa el entorno virtual
# En Linux/Mac:
source venv/bin/activate
# En Windows:
# venv\Scripts\activate

# Instala las dependencias
pip install -r requirements.txt
```

---

## ⚙️ Configuración

### Configurar la URL del Webhook

Tienes dos opciones:

#### Opción 1: Configurar en la interfaz (Recomendado)

1. Ejecuta la aplicación Streamlit (ver sección siguiente)
2. En la barra lateral, pega la URL del webhook de n8n
3. La configuración se guardará en tu sesión

#### Opción 2: Archivo de configuración

```bash
# Crea un archivo .env
cp .env.example .env

# Edita el archivo con tu editor favorito
nano .env
```

Edita el archivo `.env`:

```env
N8N_WEBHOOK_URL=https://tu-instancia-n8n.com/webhook/calificar-articulo
```

---

## 🎯 Uso

### Iniciar la Aplicación

#### Método Rápido (Linux/Mac)

```bash
cd streamlit
./run.sh
```

#### Método Manual

```bash
cd streamlit

# Activar entorno virtual
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate    # Windows

# Ejecutar Streamlit
streamlit run app.py
```

La aplicación se abrirá automáticamente en tu navegador en `http://localhost:8501`

### Evaluar un Artículo

1. **Configurar Webhook** (si no lo hiciste antes)
   - En la barra lateral, pega la URL del webhook de n8n

2. **Ingresar el Texto**
   - **Opción A:** Pega el texto directamente en el área de texto
   - **Opción B:** Sube un archivo (TXT, PDF o DOCX)

3. **Evaluar**
   - Click en el botón "🚀 Evaluar Artículo"
   - Espera unos segundos mientras la IA procesa

4. **Revisar Resultados**
   - Nota final (0-20 puntos)
   - Gráficos interactivos
   - Retroalimentación por criterio
   - Fortalezas y áreas de mejora

5. **Exportar** (opcional)
   - Click en "📥 Descargar Resultados (JSON)"

### Ejemplo de Prueba

Incluimos un archivo de ejemplo que puedes usar para probar el sistema:

```bash
# El archivo está en:
streamlit/ejemplo_articulo.txt
```

Simplemente súbelo en la aplicación o copia/pega su contenido.

---

## 📊 Rúbrica de Evaluación

### Criterios (Total: 20 puntos)

| # | Criterio | Pts | Descripción |
|---|----------|-----|-------------|
| 1 | **Contexto y relevancia** | 4 | Establece el contexto general y demuestra la importancia del tema |
| 2 | **Revisión de literatura** | 4 | Revisión exhaustiva y crítica de literatura clave |
| 3 | **Identificación del problema** | 4 | Identifica claramente el vacío en el conocimiento |
| 4 | **Objetivos/preguntas** | 4 | Objetivos claros, específicos y medibles |
| 5 | **Justificación** | 2 | Justificación sólida de contribuciones teóricas/prácticas |
| 6 | **Estructura y fluidez** | 2 | Estructura lógica y transiciones excelentes |

### Escala de Niveles

- **🟢 EXCELENTE (18-20 pts):** Supera las expectativas
- **🔵 BUENO (15-17 pts):** Cumple adecuadamente
- **🟡 REGULAR (11-14 pts):** Necesita mejoras
- **🔴 DEFICIENTE (0-10 pts):** No cumple estándares

---

## 📁 Estructura del Proyecto

```
calificador-articulos/
│
├── n8n/
│   └── workflow-calificador-articulos.json    # Workflow de n8n
│
├── streamlit/
│   ├── app.py                                 # Aplicación principal
│   ├── requirements.txt                       # Dependencias Python
│   ├── .env.example                          # Ejemplo de configuración
│   ├── run.sh                                # Script de ejecución rápida
│   └── ejemplo_articulo.txt                  # Texto de ejemplo
│
└── README.md                                  # Este archivo
```

---

## 🔧 Troubleshooting

### Error: "No se pudo conectar con el servidor n8n"

**Causa:** La URL del webhook es incorrecta o n8n no está corriendo.

**Solución:**
1. Verifica que n8n esté activo
2. Copia correctamente la URL del webhook (incluyendo https://)
3. Verifica que el workflow esté activado (toggle "Active" en verde)

### Error: "Error al parsear respuesta de IA"

**Causa:** La IA no retornó un JSON válido.

**Solución:**
1. Verifica que tu API Key de OpenAI sea válida
2. Intenta con un texto más largo y estructurado
3. Revisa el nodo "Analizar con IA" en n8n y verifica los logs

### Error: "Module not found: PyPDF2"

**Causa:** Las dependencias no están instaladas.

**Solución:**
```bash
cd streamlit
pip install -r requirements.txt
```

### La aplicación no se abre en el navegador

**Solución:**
1. Abre manualmente: http://localhost:8501
2. Si el puerto está ocupado:
   ```bash
   streamlit run app.py --server.port 8502
   ```

### Error: "El texto es muy corto"

**Causa:** El texto tiene menos de 100 caracteres.

**Solución:**
- Asegúrate de pegar/subir una introducción completa (mínimo 100 caracteres)
- Una introducción típica tiene 500-2000 palabras

---

## 🧪 Ejemplo de Request al Webhook

Si quieres integrar el sistema con otra aplicación, puedes hacer requests directos al webhook:

```bash
curl -X POST https://tu-n8n.com/webhook/calificar-articulo \
  -H "Content-Type: application/json" \
  -d '{
    "texto_articulo": "El cambio climático representa uno de los desafíos..."
  }'
```

### Respuesta Esperada

```json
{
  "success": true,
  "evaluacion": {
    "criterios": [
      {
        "numero": 1,
        "nombre": "Contexto y relevancia",
        "puntos_max": 4,
        "puntos_obtenidos": 3.8,
        "nivel": "EXCELENTE",
        "feedback": "El contexto se establece de manera..."
      },
      ...
    ],
    "nota_final": 17.5,
    "porcentaje": 87.5,
    "nivel_general": "BUENO"
  }
}
```

---

## 🔐 Seguridad y Privacidad

- Los textos son procesados temporalmente y no se almacenan
- La evaluación se realiza mediante IA con fines educativos
- **No envíes información confidencial o sensible**
- Asegura tu API Key de OpenAI y no la compartas

---

## 🚀 Mejoras Futuras

- [ ] Soporte para más idiomas
- [ ] Integración con más modelos de IA (Claude, Gemini)
- [ ] Exportación a PDF con diseño profesional
- [ ] Historial de evaluaciones
- [ ] Comparación entre versiones del artículo
- [ ] API REST independiente
- [ ] Autenticación de usuarios
- [ ] Base de datos para almacenar evaluaciones

---

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 🤝 Contribuir

¿Quieres mejorar este proyecto? ¡Contribuciones son bienvenidas!

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

---

## 📧 Contacto

Si tienes preguntas o sugerencias, puedes:

- Abrir un Issue en GitHub
- Enviar un email a: [tu-email@ejemplo.com]

---

## 🙏 Agradecimientos

- **n8n** - Por la excelente plataforma de automatización
- **Streamlit** - Por facilitar la creación de interfaces web
- **OpenAI** - Por proporcionar modelos de IA avanzados
- **Plotly** - Por las visualizaciones interactivas

---

<div align="center">

  **⭐ Si este proyecto te fue útil, considera darle una estrella en GitHub ⭐**

  Desarrollado con ❤️ para la comunidad académica

</div>
