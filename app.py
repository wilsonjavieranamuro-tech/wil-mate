import streamlit as st
from google import genai
from PIL import Image

# Configuración del nombre e ícono de tu App
st.set_page_config(page_title="Wil Mate - Tutor Matemático", page_icon="🧮", layout="centered")

st.title("🧮 Wil Mate: Solucionador Paso a Paso")
st.caption("Desde aritmética básica hasta cálculo universitario. Incluye fórmulas y métodos rápidos.")

# Leer clave segura desde Streamlit Secrets o barra lateral
api_key = st.secrets.get("GEMINI_API_KEY", "")
if not api_key:
    with st.sidebar:
        st.header("⚙️ Configuración")
        api_key = st.text_input("Pega tu API Key de Gemini:", type="password")

# Nivel educativo para adaptar la explicación
nivel = st.selectbox(
    "Nivel de explicación deseado:",
    ["Primaria / Secundaria (muy detallado y sencillo)", "Preuniversitario (con trucos y propiedades)", "Universitario / Avanzado (riguroso y formal)"]
)

# Pestañas: Escribir o Subir Foto
tab1, tab2 = st.tabs(["✍️ Escribir ejercicio", "📸 Subir foto del cuaderno/libro"])

ejercicio_texto = ""
imagen_subida = None

with tab1:
    ejercicio_texto = st.text_area(
        "Escribe el problema matemático aquí:",
        placeholder="Ejemplo: Halla el valor de x en 2(x + 3) = 4x - 10, o calcula el límite cuando x tiende a 0 de sen(x)/x"
    )

with tab2:
    archivo_foto = st.file_uploader("Sube una imagen o toma una foto al ejercicio:", type=["png", "jpg", "jpeg", "webp"])
    if archivo_foto:
        imagen_subida = Image.open(archivo_foto)
        st.image(imagen_subida, caption="Ejercicio cargado", use_container_width=True)
        ejercicio_texto = st.text_input("Indicación adicional (opcional):", placeholder="Ej: Halla solo el área sombreada")

# Botón principal para resolver
if st.button("🚀 Resolver paso a paso", type="primary", use_container_width=True):
    if not api_key:
        st.warning("⚠️ Falta configurar tu GEMINI_API_KEY en los Secretos de Streamlit.")
        st.stop()

    if not ejercicio_texto and not imagen_subida:
        st.warning("⚠️ Por favor escribe un ejercicio o sube una foto primero.")
        st.stop()

    with st.spinner("Analizando el problema, fórmulas y atajos..."):
        try:
            client = genai.Client(api_key=api_key)
            prompt_sistema = f"""
            Eres un profesor experto de matemáticas de nivel {nivel}.
            Resuelve el siguiente problema matemático con total precisión y claridad siguiendo estrictamente estas 6 secciones en español:

            1. **📌 Datos e identificación del problema:** Resume qué nos piden hallar y qué tema matemático es.
            2. **📐 Fórmulas, reglas o teoremas a utilizar:** Lista claramente las fórmulas o propiedades que se aplicarán antes de empezar.
            3. **📝 Desarrollo paso a paso (método tradicional):** Resuelve el ejercicio paso por paso sin saltarte nada. En cada paso importante, explica brevemente *por qué* se hace ese movimiento (ej. "Aplicamos propiedad distributiva", "Derivamos usando la regla de la cadena"). Usa formato LaTeX ($...$ y $$...$$) para que las ecuaciones se vean limpias.
            4. **⚡ ¿Cómo resolverlo más rápido? (Atajo o truco):** Enseña un método abreviado, propiedad directa, simplificación mental, reemplazo de valores o truco de examen para llegar a la misma respuesta en menos tiempo. Si no existe un atajo más corto, explica qué paso se puede hacer mentalmente para ahorrar tiempo.
            5. **✅ Respuesta final:** Resalta claramente el resultado final.
            6. **💡 Verificación rápida:** Muestra en 1 o 2 líneas cómo comprobar que el resultado es correcto.
            """

            contenido = [prompt_sistema]
            if ejercicio_texto:
                contenido.append(f"Ejercicio o indicación: {ejercicio_texto}")
            if imagen_subida:
                contenido.append(imagen_subida)

            respuesta = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=contenido
            )

            st.markdown("---")
            st.markdown(respuesta.text)

        except Exception as e:
            st.error(f"⚠️ Ocurrió un detalle técnico: {e}")
