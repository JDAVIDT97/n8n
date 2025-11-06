#!/usr/bin/env python3
"""
Script de prueba para verificar la conexión con el webhook de n8n
"""

import requests
import json
import sys
from datetime import datetime

# Colores para la consola
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg):
    print(f"{Colors.RED}✗ {msg}{Colors.END}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ {msg}{Colors.END}")

def print_warning(msg):
    print(f"{Colors.YELLOW}⚠ {msg}{Colors.END}")

def test_webhook(webhook_url):
    """
    Prueba la conexión con el webhook de n8n
    """
    print("\n" + "="*60)
    print("🧪 TEST DE CONEXIÓN - CALIFICADOR DE ARTÍCULOS")
    print("="*60 + "\n")

    # Texto de prueba corto
    texto_prueba = """
    El cambio climático representa uno de los desafíos más significativos del siglo XXI.
    Diversos estudios han demostrado la necesidad de implementar estrategias de mitigación.
    Sin embargo, existe un vacío en la investigación sobre regiones tropicales.
    Este estudio tiene como objetivo evaluar el impacto del cambio climático en ecosistemas amazónicos.
    Los resultados contribuirán al desarrollo de políticas ambientales más efectivas.
    """

    print_info(f"URL del webhook: {webhook_url}")
    print_info(f"Longitud del texto de prueba: {len(texto_prueba)} caracteres")
    print()

    # Preparar payload
    payload = {
        "texto_articulo": texto_prueba
    }

    print_info("Enviando request al webhook...")
    start_time = datetime.now()

    try:
        response = requests.post(
            webhook_url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60
        )

        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        print_info(f"Tiempo de respuesta: {duration:.2f} segundos")
        print()

        # Verificar código de estado
        if response.status_code == 200:
            print_success(f"Código HTTP: {response.status_code} OK")
            print()

            try:
                resultado = response.json()

                # Verificar estructura de la respuesta
                if resultado.get('success'):
                    print_success("Estructura de respuesta válida")
                    print()

                    # Mostrar resultados
                    evaluacion = resultado.get('evaluacion', {})
                    print("📊 RESULTADOS DE LA EVALUACIÓN:")
                    print("-" * 60)
                    print(f"Nota Final: {evaluacion.get('nota_final', 0):.2f} / 20")
                    print(f"Porcentaje: {evaluacion.get('porcentaje', 0):.1f}%")
                    print(f"Nivel: {evaluacion.get('nivel_general', 'N/A')}")
                    print()

                    # Mostrar criterios
                    criterios = evaluacion.get('criterios', [])
                    if criterios:
                        print("📋 DESGLOSE POR CRITERIO:")
                        print("-" * 60)
                        for criterio in criterios:
                            print(f"  {criterio['numero']}. {criterio['nombre']}: "
                                  f"{criterio['puntos_obtenidos']:.2f}/{criterio['puntos_max']} "
                                  f"({criterio['nivel']})")
                        print()

                    # Estadísticas
                    estadisticas = resultado.get('estadisticas', {})
                    if estadisticas:
                        print("📈 ESTADÍSTICAS:")
                        print("-" * 60)
                        print(f"  Criterios EXCELENTE: {estadisticas.get('criterios_excelentes', 0)}")
                        print(f"  Criterios BUENO: {estadisticas.get('criterios_buenos', 0)}")
                        print(f"  Criterios REGULAR: {estadisticas.get('criterios_regulares', 0)}")
                        print(f"  Criterios DEFICIENTE: {estadisticas.get('criterios_deficientes', 0)}")
                        print()

                    print("="*60)
                    print_success("TEST COMPLETADO CON ÉXITO ✨")
                    print("="*60)
                    return True

                else:
                    print_error("La respuesta indica un error:")
                    error_info = resultado.get('error', {})
                    print(f"  Mensaje: {error_info.get('mensaje', 'Error desconocido')}")
                    return False

            except json.JSONDecodeError:
                print_error("La respuesta no es un JSON válido")
                print(f"Respuesta recibida: {response.text[:500]}")
                return False

        else:
            print_error(f"Código HTTP: {response.status_code}")
            print(f"Respuesta: {response.text[:500]}")
            return False

    except requests.exceptions.Timeout:
        print_error("Timeout: La request tardó más de 60 segundos")
        return False

    except requests.exceptions.ConnectionError:
        print_error("Error de conexión: No se pudo conectar con el servidor")
        print_info("Verifica que:")
        print("  1. La URL del webhook sea correcta")
        print("  2. n8n esté corriendo")
        print("  3. El workflow esté activado")
        return False

    except Exception as e:
        print_error(f"Error inesperado: {str(e)}")
        return False

def main():
    print("\n🚀 Script de Prueba - Sistema de Calificación de Artículos\n")

    # Solicitar URL del webhook
    if len(sys.argv) > 1:
        webhook_url = sys.argv[1]
    else:
        print("Ingresa la URL del webhook de n8n:")
        print("(Ejemplo: https://tu-n8n.com/webhook/calificar-articulo)")
        print()
        webhook_url = input("URL: ").strip()

    if not webhook_url:
        print_error("No se proporcionó una URL")
        print()
        print("Uso: python test_conexion.py <URL_DEL_WEBHOOK>")
        print("O ejecuta sin argumentos para ingresar la URL interactivamente")
        sys.exit(1)

    # Validar formato de URL
    if not webhook_url.startswith(('http://', 'https://')):
        print_error("La URL debe comenzar con http:// o https://")
        sys.exit(1)

    # Ejecutar test
    success = test_webhook(webhook_url)

    print()
    if success:
        print_success("✅ El sistema está configurado correctamente")
        print_info("Ahora puedes ejecutar la aplicación Streamlit:")
        print()
        print("    streamlit run app.py")
        print()
        sys.exit(0)
    else:
        print_error("❌ El test falló. Revisa la configuración")
        print()
        print_info("Revisa la guía de troubleshooting en el README.md")
        print()
        sys.exit(1)

if __name__ == "__main__":
    main()
