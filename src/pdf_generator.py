from fpdf import FPDF
from typing import Dict

class PDFGenerator(FPDF):
    def __init__(self, data: Dict, color_theme: str = "blue"):
        super().__init__()
        self.data = data
        self.set_auto_page_break(auto=True, margin=15)
        self.color_theme = color_theme
        self.colors = {
            "blue": (0, 102, 204),
            "black": (0, 0, 0),
            "green": (0, 153, 76)
        }
        self.main_color = self.colors.get(color_theme, (0, 0, 0))

    def header(self):
        # Optional: Header on each page
        pass

    def section_title(self, title):
        self.set_font("Arial", "B", 12)
        self.set_text_color(*self.main_color)
        self.cell(0, 10, title.upper(), 0, 1, 'L')
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(2)
        self.set_text_color(0, 0, 0)

    def chapter_body(self, body):
        self.set_font("Arial", "", 10)
        self.multi_cell(0, 5, body)
        self.ln()

    def generate(self, filename: str = "cv.pdf"):
        self.add_page()
        
        # Name and Contact
        info = self.data.get('personal_info', {})
        self.set_font("Arial", "B", 24)
        self.set_text_color(*self.main_color)
        self.cell(0, 10, info.get('name', 'Nombre Apellido'), 0, 1, 'C')
        
        self.set_font("Arial", "", 10)
        self.set_text_color(0, 0, 0)
        contact_line = f"{info.get('email', '')} | {info.get('phone', '')} | {info.get('linkedin', '')}"
        self.cell(0, 5, contact_line, 0, 1, 'C')
        self.ln(10)

        # Summary
        if self.data.get('summary'):
            self.section_title("Perfil Profesional")
            self.chapter_body(self.data.get('summary'))

        # Experience
        if self.data.get('experience'):
            self.section_title("Experiencia Laboral")
            for exp in self.data.get('experience', []):
                self.set_font("Arial", "B", 11)
                self.cell(0, 5, f"{exp.get('role')} - {exp.get('company')}", 0, 1)
                self.set_font("Arial", "I", 10)
                self.cell(0, 5, f"{exp.get('dates')}", 0, 1)
                self.set_font("Arial", "", 10)
                self.multi_cell(0, 5, exp.get('description', ''))
                self.ln(3)

        # Education
        if self.data.get('education'):
            self.section_title("Educación")
            for edu in self.data.get('education', []):
                self.set_font("Arial", "B", 11)
                self.cell(0, 5, f"{edu.get('degree')} - {edu.get('school')}", 0, 1)
                self.set_font("Arial", "I", 10)
                self.cell(0, 5, f"{edu.get('dates')}", 0, 1)
                self.ln(3)

        # Skills
        if self.data.get('skills'):
            self.section_title("Habilidades")
            self.chapter_body(", ".join(self.data.get('skills', [])))

        self.output(filename)

def create_pdf(data: Dict, filename: str, color: str = "blue"):
    pdf = PDFGenerator(data, color_theme=color)
    pdf.generate(filename)
