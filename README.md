# AI CV Generator 🚀

Generador de Currículum Vitae optimizado para ATS impulsado por IA. Funciona en Web, Escritorio y Móvil. Soporta modo Offline y Online.

## Características

-   **Optimización ATS**: Adapta tu CV a la descripción del puesto usando IA.
-   **Multi-Modo**:
    -   ☁️ **Online**: Usa OpenAI API (requiere Key).
    -   🏠 **Offline**: Usa `llama-cpp-python` con modelos locales (<2GB) para privacidad total.
-   **OCR Integrado**: Carga tu CV antiguo (PDF/Imagen) y extrae los datos automáticamente.
-   **Multi-Idioma**: Español e Inglés (fácilmente extensible).
-   **Exportación PDF**: Genera PDFs limpios y profesionales.

## Requisitos Previos

Este proyecto usa Python. Además, para las funciones de OCR y manejo de PDFs, necesitas instalar herramientas del sistema:

### Windows
1.  **Python 3.10+**: [Descargar](https://www.python.org/downloads/)
2.  **Tesseract OCR**:
    -   Descargar instalador: [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
    -   Instalar y añadir al PATH.
3.  **Poppler** (para leer PDFs):
    -   Descargar: [Poppler for Windows](http://blog.alivate.com.au/poppler-windows/)
    -   Extraer y añadir `bin/` al PATH.
4.  **C++ Build Tools** (para compilar llama-cpp):
    -   Instalar Visual Studio Build Tools con "Desktop development with C++".

### Mac/Linux
```bash
brew install tesseract poppler # Mac
sudo apt install tesseract-ocr poppler-utils # Linux
```

## Instalación

1.  Clonar repositorio:
    ```bash
    git clone https://github.com/tu-usuario/ai-cv-generator.git
    cd ai-cv-generator
    ```

2.  Crear entorno virtual:
    ```bash
    python -m venv venv
    .\venv\Scripts\activate  # Windows
    source venv/bin/activate # Mac/Linux
    ```

3.  Instalar dependencias:
    ```bash
    pip install -r requirements.txt
    ```
    *Nota: Si tienes problemas instalando `llama-cpp-python`, consulta su [documentación oficial](https://github.com/abetlen/llama-cpp-python) para tu hardware específico.*

## Uso

### Modo Web / Escritorio
Ejecuta la aplicación:
```bash
streamlit run app.py
```
Se abrirá automáticamente en tu navegador.

### Modo Smartphone 📱
1.  Asegúrate de que tu PC y móvil estén en la misma red Wi-Fi.
2.  Ejecuta: `streamlit run app.py --server.address 0.0.0.0`
3.  En tu móvil, abre el navegador y ve a: `http://<IP-DE-TU-PC>:8501`

### Modo Offline (IA Local)
1.  En la aplicación, selecciona "Offline (Local LLM)" en la barra lateral.
2.  Si no tienes el modelo, el sistema te ofrecerá descargarlo (TinyLlama ~1.1GB).
3.  ¡Listo! Generación de texto sin internet.

## Estructura del Proyecto
-   `app.py`: Interfaz principal.
-   `src/`: Motores de lógica (OCR, LLM, PDF).
-   `locales/`: Archivos de traducción.
-   `cv_storage/`: Almacenamiento local cifrado de CVs.

## Licencia
MIT
