# 🏗️ Arquitectura del Sistema

## Visión General

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USUARIO                                     │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ Sube texto/archivo
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND                               │
│                                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐         │
│  │ Upload   │  │ Text     │  │ Config   │  │ Results  │         │
│  │ Files    │  │ Input    │  │ Panel    │  │ Display  │         │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘         │
│                                                                     │
│  • Extracción de texto (PDF, DOCX, TXT)                          │
│  • Validación de entrada                                          │
│  • Visualización de resultados                                    │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ HTTP POST (JSON)
                             │ {"texto_articulo": "..."}
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      N8N BACKEND WORKFLOW                           │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ 1. WEBHOOK                                                   │ │
│  │    - Recibe POST request                                     │ │
│  │    - Extrae texto del body                                   │ │
│  └────────────┬─────────────────────────────────────────────────┘ │
│               │                                                     │
│               ▼                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ 2. PREPARAR PROMPT (JavaScript)                              │ │
│  │    - Valida longitud del texto                               │ │
│  │    - Construye prompt con rúbrica                            │ │
│  │    - Estructura instrucciones para IA                        │ │
│  └────────────┬─────────────────────────────────────────────────┘ │
│               │                                                     │
│               ▼                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ 3. ANALIZAR CON IA                                           │ │
│  │    - Envía prompt a OpenAI/Anthropic                         │ │
│  │    - Espera respuesta JSON estructurada                      │ │
│  │    - Timeout: 60 segundos                                    │ │
│  └────────────┬─────────────────────────────────────────────────┘ │
│               │                                                     │
│               ▼                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ 4. PROCESAR RESULTADO (JavaScript)                           │ │
│  │    - Parsea JSON de la IA                                    │ │
│  │    - Calcula estadísticas                                    │ │
│  │    - Valida estructura de 6 criterios                        │ │
│  │    - Determina nivel general                                 │ │
│  └────────────┬─────────────────────────────────────────────────┘ │
│               │                                                     │
│               ▼                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ 5. RESPONDER WEBHOOK                                         │ │
│  │    - Retorna JSON con evaluación                             │ │
│  │    - Incluye metadatos y estadísticas                        │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                                                                     │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             │ HTTP 200 Response (JSON)
                             │ {"success": true, "evaluacion": {...}}
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND                               │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ VISUALIZACIÓN DE RESULTADOS                                  │ │
│  │                                                              │ │
│  │  • Nota Final (Gauge Chart)                                  │ │
│  │  • Gráfico de Distribución (Pie Chart)                       │ │
│  │  • Desglose por Criterio (Bar Chart)                         │ │
│  │  • Comentario General                                        │ │
│  │  • Fortalezas y Áreas de Mejora                              │ │
│  │  • Feedback Detallado por Criterio                           │ │
│  │  • Exportación a JSON                                        │ │
│  └──────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Flujo de Datos Detallado

### 1. Entrada de Datos

```
Usuario → [TXT | PDF | DOCX] → Streamlit
                                    │
                                    ├─ PyPDF2 (si es PDF)
                                    ├─ python-docx (si es DOCX)
                                    └─ read() (si es TXT)
                                    │
                                    ▼
                              Texto Extraído
```

### 2. Preparación del Prompt

```
Texto Extraído
    │
    ├─ Validación (min 100 caracteres)
    │
    ├─ Construcción del Prompt:
    │   │
    │   ├─ Rúbrica completa (6 criterios)
    │   ├─ Instrucciones de evaluación
    │   ├─ Formato de respuesta (JSON)
    │   └─ Texto a evaluar
    │
    └─ Envío a n8n via HTTP POST
```

### 3. Procesamiento por IA

```
Prompt → IA (OpenAI/Anthropic)
             │
             ├─ Análisis contextual
             ├─ Evaluación por criterios
             ├─ Asignación de puntuaciones
             └─ Generación de feedback
             │
             ▼
    JSON Estructurado {
        criterios: [...],
        nota_final: X,
        comentario_general: "...",
        fortalezas: [...],
        areas_mejora: [...]
    }
```

### 4. Visualización

```
JSON de Evaluación
    │
    ├─ Plotly Gauge Chart (Nota Final)
    ├─ Plotly Pie Chart (Distribución)
    ├─ Plotly Bar Chart (Por Criterio)
    ├─ Markdown + CSS (Feedback Detallado)
    └─ JSON Download Button
    │
    ▼
Usuario ve resultados interactivos
```

---

## Estructura de Datos

### Request (Streamlit → n8n)

```json
{
  "texto_articulo": "El cambio climático representa..."
}
```

### Response (n8n → Streamlit)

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
      // ... 5 criterios más
    ],
    "nota_final": 17.5,
    "nota_maxima": 20,
    "porcentaje": 87.5,
    "nivel_general": "BUENO",
    "comentario_general": "La introducción muestra...",
    "fortalezas": ["...", "..."],
    "areas_mejora": ["...", "..."]
  },
  "estadisticas": {
    "criterios_excelentes": 2,
    "criterios_buenos": 3,
    "criterios_regulares": 1,
    "criterios_deficientes": 0,
    "promedio_por_criterio": 2.92
  },
  "metadata": {
    "fecha_evaluacion": "2025-01-06T12:34:56.789Z",
    "version_rubrica": "1.0"
  }
}
```

---

## Componentes Tecnológicos

### Frontend Stack

```
┌─────────────────────────────────────┐
│          Streamlit 1.31.0           │
│  (Framework de UI en Python)        │
├─────────────────────────────────────┤
│  Plotly 5.18.0                      │
│  (Gráficos interactivos)            │
├─────────────────────────────────────┤
│  Pandas 2.2.0                       │
│  (Manipulación de datos)            │
├─────────────────────────────────────┤
│  PyPDF2 3.0.1                       │
│  (Lectura de PDFs)                  │
├─────────────────────────────────────┤
│  python-docx 1.1.0                  │
│  (Lectura de DOCX)                  │
├─────────────────────────────────────┤
│  Requests 2.31.0                    │
│  (Cliente HTTP)                     │
└─────────────────────────────────────┘
```

### Backend Stack

```
┌─────────────────────────────────────┐
│            n8n Workflow             │
│  (Orquestación de procesos)         │
├─────────────────────────────────────┤
│  Node.js (Runtime)                  │
│  JavaScript (Lógica de negocio)     │
├─────────────────────────────────────┤
│  OpenAI API / Anthropic API         │
│  (Modelos de IA)                    │
└─────────────────────────────────────┘
```

---

## Patrones de Diseño

### 1. Webhook Pattern
```
Request → Webhook → Process → Response
```
**Ventajas:**
- Asíncrono
- Escalable
- Desacoplado

### 2. Pipeline Pattern
```
Input → Validate → Transform → AI Process → Aggregate → Output
```
**Ventajas:**
- Modular
- Fácil de debuggear
- Reutilizable

### 3. Error Handling Pattern
```
Try Process
  ├─ Success → Return Result
  └─ Error → Catch → Format Error → Return Error Response
```
**Ventajas:**
- Robusto
- Informativo
- Predecible

---

## Consideraciones de Escalabilidad

### Horizontal Scaling

```
              Load Balancer
                   │
      ┌────────────┼────────────┐
      │            │            │
   n8n-1        n8n-2        n8n-3
      │            │            │
      └────────────┼────────────┘
                   │
              PostgreSQL
           (Estado compartido)
```

### Vertical Scaling

- **CPU:** Aumentar para procesar más requests simultáneos
- **RAM:** Aumentar para manejar textos más largos
- **Network:** Mejorar para reducir latencia con APIs de IA

### Caching Strategy

```
Request → Cache Check
           │
           ├─ Hit → Return Cached Result
           └─ Miss → Process → Store in Cache → Return Result
```

**Implementación sugerida:**
- Redis para cache de evaluaciones
- Key: hash(texto_articulo)
- TTL: 24 horas

---

## Seguridad

### Puntos de Control

1. **Input Validation**
   - Límite de tamaño de texto (max 50KB)
   - Sanitización de caracteres especiales
   - Rate limiting (max 10 requests/min por IP)

2. **API Security**
   - API Keys en variables de entorno
   - No exponer keys en logs
   - Rotación periódica de keys

3. **Data Privacy**
   - No almacenar textos evaluados
   - No compartir con terceros
   - Cumplir con GDPR/CCPA

### Flujo de Seguridad

```
Request
  │
  ├─ Rate Limit Check
  │   └─ Reject if exceeded
  │
  ├─ Size Validation
  │   └─ Reject if > 50KB
  │
  ├─ Sanitization
  │   └─ Clean special characters
  │
  ├─ Process
  │
  └─ No Storage
```

---

## Monitoreo y Logging

### Métricas Clave

```
┌─────────────────────────────────────┐
│  Requests/min                       │
│  Average Response Time              │
│  Error Rate                         │
│  AI API Latency                     │
│  Success Rate                       │
└─────────────────────────────────────┘
```

### Logs Recomendados

```
[timestamp] REQUEST: {text_length: 1250}
[timestamp] VALIDATION: OK
[timestamp] AI_CALL: START
[timestamp] AI_CALL: END (duration: 3.2s)
[timestamp] RESPONSE: {nota_final: 17.5}
```

---

## Futuras Mejoras

### Corto Plazo (1-3 meses)
- [ ] Cache con Redis
- [ ] Rate limiting
- [ ] Autenticación de usuarios
- [ ] Base de datos para historial

### Medio Plazo (3-6 meses)
- [ ] Comparación entre versiones
- [ ] Exportación a PDF estilizado
- [ ] Soporte para más idiomas
- [ ] API REST independiente

### Largo Plazo (6-12 meses)
- [ ] Machine Learning para mejorar rúbrica
- [ ] Dashboard de analytics
- [ ] Integración con LMS (Moodle, Canvas)
- [ ] Mobile app

---

**Esta arquitectura permite un sistema robusto, escalable y mantenible. 🚀**
