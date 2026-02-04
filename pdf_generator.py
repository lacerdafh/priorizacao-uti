from fpdf import FPDF
from datetime import datetime
import io

class PDF(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 16)
        self.cell(0, 10, 'Sistema de Priorização de UTI - Relatório de Decisão', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Gerado em {datetime.now().strftime("%d/%m/%Y %H:%M")} - Página ' + str(self.page_no()), 0, 0, 'C')

def create_pdf(requester, need, comorb_text, katz, priority, result_text):
    pdf = PDF()
    pdf.add_page()
    pdf.set_font("helvetica", size=12)
    
    # 1. Label Space
    # Draw a box for the label
    # x, y, w, h
    pdf.set_fill_color(240, 240, 240)
    pdf.rect(10, 30, 190, 20, 'DF')
    
    pdf.set_xy(10, 32)
    pdf.set_font("helvetica", 'B', 10)
    pdf.cell(190, 8, "COLE A ETIQUETA DO PACIENTE AQUI", 0, 1, 'C')
    pdf.set_font("helvetica", size=8)
    pdf.cell(190, 4, "(Ou escreva o nome/ID manualmente se etiqueta indisponível)", 0, 1, 'C')
    
    pdf.ln(12) # Move cursor down past the box
    
    # 2. Medical Info
    pdf.set_font("helvetica", 'B', 12)
    pdf.cell(0, 10, f"Médico Solicitante: {requester if requester else '__________________'}", 0, 1)
    
    pdf.ln(5)
    
    # 3. Clinical Data
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "Dados Clínicos", 0, 1)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    pdf.set_font("helvetica", 'B', 11)
    pdf.write(5, "Necessidade Atual: ")
    pdf.set_font("helvetica", '', 11)
    pdf.multi_cell(0, 5, need)
    pdf.ln(2)
    
    pdf.set_font("helvetica", 'B', 11)
    pdf.write(5, "Comorbidades: ")
    pdf.set_font("helvetica", '', 11)
    pdf.multi_cell(0, 5, comorb_text)
    pdf.ln(2)

    pdf.set_font("helvetica", 'B', 11)
    pdf.write(5, "Funcionalidade (Katz): ")
    pdf.set_font("helvetica", '', 11)
    pdf.multi_cell(0, 5, katz)
    pdf.ln(10)
    
    # 4. Result
    pdf.ln(5)
    pdf.set_font("helvetica", 'B', 14)
    pdf.cell(0, 10, "Resultado da Avaliação", 0, 1)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)
    
    pdf.set_font("helvetica", 'B', 16)
    if priority == "PRIORIDADE 1":
        pdf.set_text_color(178, 34, 34) # Firebrick
    elif priority == "PRIORIDADE 2":
        pdf.set_text_color(255, 140, 0) # Orange
    elif priority == "PRIORIDADE 3":
        pdf.set_text_color(50, 205, 50) # Lime Green
    elif priority == "PRIORIDADE 4":
        pdf.set_text_color(30, 144, 255) # Dodger Blue
    elif priority == "PRIORIDADE 5":
        pdf.set_text_color(128, 0, 128) # Purple
        
    pdf.cell(0, 10, f"Classificação: {priority}", 0, 1, 'C')
    
    pdf.set_text_color(0, 0, 0) # Reset to black
    pdf.set_font("helvetica", '', 11)
    pdf.multi_cell(0, 5, result_text, align='C')
    pdf.ln(5)
    
            
    # 5. Signature
    pdf.ln(40)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.cell(0, 5, "Carimbo e Assinatura do Médico", 0, 1, 'C')
    
    # Output
    return bytes(pdf.output())
