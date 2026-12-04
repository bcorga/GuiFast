import os
import time
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv
import sys

# Intentar cargar .env de forma segura sin romper el inicio en Railway
try:
    dotenv_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
    load_dotenv(dotenv_path)
except Exception:
    print("⚠️ No se pudo cargar el archivo .env local (Normal en producción)")

app = Flask(__name__)

# Permite que tu frontend acceda al backend tanto en localhost como en producción
CORS(app, resources={r"/*": {"origins": "*"}})

# 1. DEFINICIÓN DEL MODO DE GENERACIÓN
GENERATOR_MODE = os.environ.get("GENERATOR_MODE", "OPENAI") 

# Variables globales para el modo LOCAL
tokenizer = None
model = None
GENERATOR = None

# 2. INICIALIZACIÓN CONDICIONAL OPTIMIZADA
if GENERATOR_MODE == 'LOCAL':
    print("🤖 Iniciando en modo LOCAL: Cargando modelo fine-tuneado...")
    # OPTIMIZACIÓN: Solo importamos librerías pesadas si realmente se va a usar el modo LOCAL
    from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
    MODEL_PATH = "guion-model"
    try:
        tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH, use_fast=False)
        model = AutoModelForCausalLM.from_pretrained(MODEL_PATH)
        GENERATOR = pipeline("text-generation", model=model, tokenizer=tokenizer)
    except Exception as e:
        print(f"❌ ERROR: No se pudo cargar el modelo local: {e}. Cambiando a modo OPENAI.")
        GENERATOR_MODE = 'OPENAI'
        
if GENERATOR_MODE == 'OPENAI':
    print("☁️ Iniciando en modo OPENAI: Cliente de API inicializado.")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("⚠️ ALERTA CRÍTICA: OPENAI_API_KEY no encontrada en las variables de entorno.")
    OPENAI_CLIENT = OpenAI(api_key=api_key)

# Función para limpiar repeticiones (se mantiene)
def limpiar_repeticiones(texto):
    lineas = texto.split("\n")
    unicas = []
    for linea in lineas:
        if len(unicas) == 0 or linea.strip() != unicas[-1].strip():
            unicas.append(linea.strip())
    return "\n".join(unicas[:20])

# --- LÓGICA DE GENERACIÓN ---

def generate_local(estructura_prompt):
    """Llama a tu modelo fine-tuned de Hugging Face."""
    result = GENERATOR(
        estructura_prompt,
        max_length=250,
        do_sample=True,
        temperature=0.85, 
        top_k=50,
        top_p=0.95,
        repetition_penalty=5.0,
        num_return_sequences=1
    )
    return result[0]["generated_text"]

def generate_openai(prompt, tono, estilo):
    """Llama a la API de OpenAI."""
    system_prompt = f"Eres un creador de guiones profesional latinoamericano. Tu tarea es escribir un extracto de guion coherente y bien estructurado (con descripciones y diálogos). Estilo: {estilo}, Tono: {tono}."
    user_prompt = f"Tema/Título: {prompt}"

    response = OPENAI_CLIENT.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        max_tokens=800,
        temperature=0.7,
    )
    # CORRECCIÓN DEFINITIVA: Acceso correcto al índice [0] de las elecciones
    return response.choices[0].message.content


# Endpoint principal
@app.route("/generate", methods=["POST"])
def generate():
    data = request.json
    prompt = data.get("prompt", "").strip()
    tono = data.get("tone", "neutral")
    estilo = data.get("estilo", "general")

    if len(prompt) < 5:
        return jsonify({"error": "Prompt demasiado corto"}), 400

    estructura_prompt_header = f"[estilo: {estilo}][tono: {tono}]\n[TÍTULO] {prompt}\n"

        # =========================================================================
    # INICIO BLOQUE DE PRUEBA (Borrar este bloque cuando termines la demo)
    # =========================================================================
    time.sleep(2)  # Pausa de 2 segundos para simular el tiempo de generación de la IA
    guion_prueba = """**Título: Conoce los 4 Tipos de Agarre en el Pole Dance**

**INT. ESTUDIO DE POLE DANCE - DÍA**

La luz natural entra por un amplio ventanal que da hacia edificios urbanos. En un salón con piso de madera, espejos de pared completa y dos barras metálicas verticales, dos instructoras vestidas con conjuntos deportivos de dos piezas en tonos tierra se encuentran de pie junto a una de las barras, sosteniendo un pequeño micrófono inalámbrico. Sobre la imagen aparece el texto: "Conoce los 4 TIPOS DE AGARRE en el Pole Dance".

**INSTRUCTORA 1 (DERECHA)**
(sonriente, mirando a cámara mientras sostiene el micrófono)
¿Sabías que en pole dance tenemos diferentes tipos de agarre?

**INSTRUCTORA 2 (IZQUIERDA)**
(toma el micrófono, con entusiasmo y cercanía)
Y hoy te vamos a enseñar cuatro de ellos que debes saber.

**CORTAR A: PRIMER PLANO - BARRA DE POLE DANCE**
Comienza música electrónica con ritmo marcado. La cámara enfoca de cerca las manos sujetando la barra vertical de metal. En pantalla aparece el texto: "Basic Grip".

**PLANO GENERAL - ESTUDIO DE POLE DANCE**
Una alumna vestida con conjunto deportivo negro realiza un giro alrededor de la barra utilizando el agarre básico con ambas manos y enganchando una pierna.

**CORTAR A: PRIMER PLANO - MANOS EN LA BARRA**
La cámara muestra el detalle de las manos colocando una palma en forma de copa invertida sobre la barra. En pantalla aparece el texto: "Cup Grip".

**PLANO MEDIO - INSTRUCTORA 1 EN INVERSIÓN**
La instructora de conjunto verde olivo ejecuta una inversión sosteniendo todo su peso con el Cup Grip mientras abre las piernas en un split aéreo.

**CORTAR A: PLANO MEDIO - INSTRUCTORA 2 INVERTIDA**
La instructora de conjunto marrón se encuentra boca abajo en la barra, mostrando la rotación de su brazo superior. En pantalla aparece el texto: "Twisted Grip". La cámara abre el plano para mostrar la figura invertida completa con las piernas extendidas en el aire.

**CORTAR A: PRIMER PLANO - BRAZO Y CODO EN LA BARRA**
La cámara enfoca a la instructora de conjunto verde olivo enganchando el pliegue de su codo alrededor de la barra mientras su mano contraria sujeta más arriba. En pantalla aparece el texto: "Elbow Grip".

**PLANO GENERAL - ESTUDIO DE POLE DANCE**
La cámara se aleja para mostrar la figura final suspendida en el aire: la instructora mantiene el equilibrio apoyada en su codo, con una mano sobre su cadera y las piernas extendidas hacia los lados mientras la música se desvanece."""

    return jsonify({
        "generated_text": estructura_prompt_header + "\n" + guion_prueba
    })
    # =========================================================================
    # FIN BLOQUE DE PRUEBA
    # =========================================================================
    
    
    try:
        if GENERATOR_MODE == 'LOCAL':
            texto_generado = generate_local(estructura_prompt_header)
        elif GENERATOR_MODE == 'OPENAI':
            texto_generado = generate_openai(prompt, tono, estilo)

        guion_limpio = limpiar_repeticiones(texto_generado)

        return jsonify({
            "generated_text": estructura_prompt_header + "\n" + guion_limpio
        })

    except Exception as e:
        error_type = "Local Model Error" if GENERATOR_MODE == 'LOCAL' else "OpenAI API Error"
        return jsonify({
            "error": f"Error de generación ({error_type}): {str(e)}",
            "mode": GENERATOR_MODE,
            "prompt_usado": estructura_prompt_header
        }), 500

if __name__ == "__main__":
    # CORRECCIÓN: Lee el puerto dinámico asignado por Railway
    puerto = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=puerto, debug=False) # debug=False es mejor para producción
