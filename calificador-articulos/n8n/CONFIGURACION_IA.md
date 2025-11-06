# 🤖 Configuración de Modelos de IA

El workflow de n8n puede trabajar con diferentes proveedores de IA. Aquí te explicamos cómo configurar cada uno.

## 📋 Tabla de Contenidos

- [OpenAI (GPT)](#openai-gpt)
- [Anthropic (Claude)](#anthropic-claude)
- [Alternativas Open Source](#alternativas-open-source)
- [Comparación de Modelos](#comparación-de-modelos)

---

## OpenAI (GPT)

### Obtener API Key

1. Ve a [platform.openai.com](https://platform.openai.com)
2. Crea una cuenta o inicia sesión
3. Ve a **API Keys** en el menú
4. Click en **"Create new secret key"**
5. Copia la key (empieza con `sk-...`)

### Configurar en n8n

1. En n8n: **Settings → Credentials → Add Credential**
2. Busca **"OpenAI"**
3. Pega tu API Key
4. Guarda con nombre: `OpenAI API`

### Modelos Recomendados

| Modelo | Costo | Velocidad | Calidad |
|--------|-------|-----------|---------|
| `gpt-4o-mini` | 💰 Bajo | ⚡ Rápido | ⭐⭐⭐ |
| `gpt-4o` | 💰💰 Medio | ⚡⚡ Medio | ⭐⭐⭐⭐⭐ |
| `gpt-4-turbo` | 💰💰💰 Alto | ⚡ Rápido | ⭐⭐⭐⭐⭐ |

**Recomendación:** `gpt-4o-mini` para testing, `gpt-4o` para producción.

### Configurar el Nodo

En el nodo **"Analizar con IA"**:

```json
{
  "model": "gpt-4o-mini",
  "temperature": 0.3,
  "maxTokens": 2000
}
```

---

## Anthropic (Claude)

### Obtener API Key

1. Ve a [console.anthropic.com](https://console.anthropic.com)
2. Crea una cuenta
3. Ve a **API Keys**
4. **Get API Key** o **Create Key**
5. Copia la key (empieza con `sk-ant-...`)

### Configurar en n8n

1. En n8n: **Settings → Credentials → Add Credential**
2. Busca **"Anthropic"** o **"Claude"**
3. Pega tu API Key
4. Guarda con nombre: `Anthropic API`

### Modificar el Workflow

**Reemplaza el nodo "Analizar con IA":**

1. Elimina el nodo actual de OpenAI
2. Agrega un nuevo nodo: **"Anthropic Chat Model"**
3. Configura:

```json
{
  "model": "claude-3-5-sonnet-20241022",
  "temperature": 0.3,
  "maxTokens": 2000
}
```

4. Conecta igual que antes: `Preparar Prompt → Anthropic → Procesar Resultado`

### Modelos Recomendados

| Modelo | Costo | Velocidad | Calidad |
|--------|-------|-----------|---------|
| `claude-3-haiku-20240307` | 💰 Bajo | ⚡⚡⚡ Rápido | ⭐⭐⭐ |
| `claude-3-5-sonnet-20241022` | 💰💰 Medio | ⚡⚡ Medio | ⭐⭐⭐⭐⭐ |
| `claude-3-opus-20240229` | 💰💰💰 Alto | ⚡ Lento | ⭐⭐⭐⭐⭐ |

**Recomendación:** `claude-3-5-sonnet-20241022` (mejor balance calidad/precio).

---

## Alternativas Open Source

### Ollama (Local)

**Ventajas:**
- ✅ Gratis
- ✅ Privacidad total
- ✅ Sin límites de uso

**Desventajas:**
- ❌ Requiere hardware potente
- ❌ Menor calidad que GPT-4/Claude

#### Instalación

```bash
# Instalar Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Descargar modelo
ollama pull llama3.1:8b
```

#### Configurar en n8n

1. Agrega nodo **"Ollama Chat Model"**
2. Configura:
   - **Base URL:** `http://localhost:11434`
   - **Model:** `llama3.1:8b`
   - **Temperature:** `0.3`

### Modelos Recomendados para Ollama

- `llama3.1:8b` - Balance
- `mistral:7b` - Rápido
- `mixtral:8x7b` - Alta calidad (requiere 48GB RAM)

---

## Comparación de Modelos

### Para Evaluación Académica

| Proveedor | Modelo | Calidad | Velocidad | Costo/1000 eval | Recomendado |
|-----------|--------|---------|-----------|-----------------|-------------|
| OpenAI | gpt-4o-mini | ⭐⭐⭐⭐ | ⚡⚡⚡ | $0.50 | ✅ Testing |
| OpenAI | gpt-4o | ⭐⭐⭐⭐⭐ | ⚡⚡ | $2.00 | ✅ Producción |
| Anthropic | claude-3-5-sonnet | ⭐⭐⭐⭐⭐ | ⚡⚡ | $1.50 | ✅ Producción |
| Anthropic | claude-3-haiku | ⭐⭐⭐ | ⚡⚡⚡ | $0.30 | ✅ Testing |
| Ollama | llama3.1:8b | ⭐⭐⭐ | ⚡⚡ | Gratis | ✅ Local |

### Recomendaciones por Caso de Uso

#### 🎓 Para Instituciones Educativas
**Recomendado:** Claude 3.5 Sonnet
- Excelente comprensión contextual
- Muy bueno en análisis académico
- Precio razonable

#### 💼 Para Uso Comercial
**Recomendado:** GPT-4o
- Mayor ecosistema de herramientas
- Mejor documentación
- Alta velocidad

#### 🔬 Para Investigación/Testing
**Recomendado:** GPT-4o-mini
- Muy económico
- Suficientemente bueno
- Rápido

#### 🏠 Para Uso Personal
**Recomendado:** Ollama + Llama 3.1
- Completamente gratis
- Sin enviar datos a terceros
- Suficiente calidad

---

## 🔧 Ajuste Fino de Parámetros

### Temperature

```
0.0 - 0.3  → Respuestas consistentes y predecibles (recomendado para evaluación)
0.4 - 0.7  → Balance entre creatividad y consistencia
0.8 - 1.0  → Respuestas más creativas y variadas
```

**Para este sistema:** `0.3` es óptimo.

### Max Tokens

```
500   → Evaluación muy breve
1000  → Evaluación estándar
2000  → Evaluación detallada (recomendado)
4000  → Evaluación exhaustiva (puede ser excesivo)
```

**Para este sistema:** `2000` es óptimo.

### Top P

```
0.9 - 1.0  → Más diversidad en respuestas
0.5 - 0.8  → Más enfocado y consistente
```

**Para este sistema:** Dejar en default (0.95).

---

## 💡 Tips de Optimización

### Reducir Costos

1. **Usa modelos pequeños para testing**
   - GPT-4o-mini en lugar de GPT-4o
   - Claude Haiku en lugar de Sonnet

2. **Limita maxTokens**
   - Reduce a 1500 si no necesitas tanto detalle

3. **Cachea resultados**
   - Guarda evaluaciones en base de datos
   - Evita re-evaluar el mismo texto

### Mejorar Calidad

1. **Aumenta temperature ligeramente** (0.4-0.5)
   - Da feedback más natural
   - Menos repetitivo

2. **Usa modelos grandes para textos complejos**
   - GPT-4o o Claude Opus para tesis doctorales
   - Modelos mini para artículos cortos

3. **Ajusta el prompt**
   - Agrega ejemplos de evaluaciones buenas
   - Especifica más el estilo de feedback

---

## ❓ FAQ

### ¿Puedo usar varios modelos simultáneamente?

Sí, puedes duplicar el workflow y configurar diferentes modelos. Luego compara resultados.

### ¿Qué modelo es más barato?

Ollama (gratis) > Claude Haiku > GPT-4o-mini > Claude Sonnet > GPT-4o

### ¿Qué modelo da mejor feedback académico?

Por experiencia: Claude 3.5 Sonnet > GPT-4o > Claude Opus > GPT-4o-mini

### ¿Puedo cambiar de modelo sin modificar el workflow?

Sí, solo cambia las credenciales y el nombre del modelo en el nodo de IA.

---

## 📞 Soporte

Si tienes problemas configurando algún proveedor, revisa:

- [Documentación de n8n](https://docs.n8n.io/)
- [OpenAI API Docs](https://platform.openai.com/docs)
- [Anthropic API Docs](https://docs.anthropic.com/)
- [Ollama Docs](https://ollama.com/docs)

---

**¡Ahora puedes elegir el modelo que mejor se adapte a tus necesidades! 🎉**
