# 🚀 Guía de Inicio Rápido

Esta guía te ayudará a poner en marcha el sistema en **menos de 10 minutos**.

## ⚡ Pasos Rápidos

### 1. Configurar n8n (5 minutos)

```bash
# Si usas Docker:
docker run -d --name n8n -p 5678:5678 n8nio/n8n

# O con npm:
npm install -g n8n && n8n start
```

**Accede a:** http://localhost:5678

1. Crea cuenta en n8n
2. Configura credencial de OpenAI:
   - Settings → Credentials → Add → OpenAI
   - Pega tu API Key: `sk-...`
3. Importa workflow:
   - Workflows → Import → Selecciona `n8n/workflow-calificador-articulos.json`
4. Activa el workflow (toggle verde)
5. **Copia la URL del webhook** que aparece en el primer nodo

### 2. Configurar Streamlit (3 minutos)

```bash
cd streamlit

# Crear entorno virtual e instalar dependencias
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Ejecutar (1 minuto)

```bash
# Opción 1: Script automático (Linux/Mac)
./run.sh

# Opción 2: Manual
streamlit run app.py
```

**Accede a:** http://localhost:8501

### 4. Usar (30 segundos)

1. En la barra lateral, pega la **URL del webhook de n8n**
2. Pega un texto o sube el archivo `ejemplo_articulo.txt`
3. Click en **"🚀 Evaluar Artículo"**
4. ¡Listo! 🎉

---

## 🎯 Checklist de Verificación

- [ ] n8n está corriendo
- [ ] Workflow importado y activado
- [ ] Credencial de OpenAI configurada
- [ ] URL del webhook copiada
- [ ] Dependencias de Streamlit instaladas
- [ ] Aplicación Streamlit corriendo
- [ ] URL del webhook pegada en Streamlit
- [ ] Prueba con `ejemplo_articulo.txt` exitosa

---

## 🆘 Problemas Comunes

### "No se pudo conectar con el servidor n8n"
→ Verifica que la URL del webhook sea correcta y n8n esté activo

### "Error al parsear respuesta de IA"
→ Verifica tu API Key de OpenAI en las credenciales de n8n

### "Module not found"
→ Ejecuta: `pip install -r requirements.txt`

---

## 📚 ¿Necesitas más ayuda?

Lee el **README.md** completo para instrucciones detalladas.

---

**¡Ahora estás listo para calificar artículos! 🎓**
