import os
import requests
from typing import Dict, List, Optional

# Try importing local LLM libs
try:
    from llama_cpp import Llama
    HAS_LOCAL_LLM = True
except ImportError:
    HAS_LOCAL_LLM = False

try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

class LLMEngine:
    def __init__(self, mode: str = "online", model_path: str = "models/tinyllama-1.1b-chat.Q4_K_M.gguf", api_key: str = None):
        self.mode = mode
        self.model_path = model_path
        self.api_key = api_key
        self.local_model = None
        self.client = None

        if self.mode == "offline":
            if not HAS_LOCAL_LLM:
                raise ImportError("llama-cpp-python no está instalado. Instálalo para modo offline.")
            if os.path.exists(self.model_path):
                self.local_model = Llama(
                    model_path=self.model_path,
                    n_ctx=2048,
                    n_threads=4,
                    verbose=False
                )
            else:
                print(f"Modelo no encontrado en {self.model_path}. Usando Mock/Online si es posible.")

        elif self.mode == "online":
            if HAS_OPENAI and api_key:
                self.client = OpenAI(api_key=api_key)

    def download_small_model(self):
        """Downloads a small (<1GB) model for offline use."""
        url = "https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF/resolve/main/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        if not os.path.exists(self.model_path):
            print("Descargando modelo offline...")
            response = requests.get(url, stream=True)
            with open(self.model_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print("Descarga completada.")

    def generate_content(self, prompt: str, system_prompt: str = "Eres un experto en RRHH.") -> str:
        full_prompt = f"{system_prompt}\n\nUsuario: {prompt}\n\nAsistente:"
        
        if self.mode == "offline" and self.local_model:
            output = self.local_model(
                full_prompt,
                max_tokens=512,
                stop=["Usuario:", "Asistente:"],
                echo=False
            )
            return output['choices'][0]['text'].strip()
            
        elif self.mode == "online" and self.client:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content
            
        else:
            return "Modo AI no configurado correctamente o modelo no encontrado. (Mock Response: CV Generado)"

    def optimize_cv(self, cv_data: Dict, job_description: str) -> Dict:
        """
        Uses LLM to rewrite CV fields based on job description.
        Returns updated CV data structure.
        """
        # Simplification: Only optimizing the summary/profile for now
        prompt = f"""
        Actúa como un experto en CVs y ATS. Optimiza el siguiente perfil profesional para la oferta de trabajo.
        
        Oferta: {job_description[:500]}...
        
        Perfil Actual: {cv_data.get('summary', '')}
        
        Genera solo el texto del nuevo perfil optimizado.
        """
        new_summary = self.generate_content(prompt)
        cv_data['summary'] = new_summary
        return cv_data

    def generate_cover_letter(self, cv_data: Dict, job_description: str) -> str:
        prompt = f"""
        Escribe una carta de presentación corta y profesional para esta oferta:
        {job_description[:500]}...
        
        Basado en este candidato:
        {cv_data.get('personal_info', {}).get('name', 'Candidato')}
        Experiencia: {str(cv_data.get('experience', []))[:300]}...
        """
        return self.generate_content(prompt)
