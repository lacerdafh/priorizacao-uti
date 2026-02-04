import streamlit as st
from fluxograma_uti import draw_flowchart
from pdf_generator import create_pdf
import time

st.set_page_config(layout="wide", page_title="Sistema de Priorização de UTI")

st.title("🏥 Sistema de Apoio à Decisão - Priorização de Leitos de UTI")
st.markdown("---")

# --- SIDEBAR (INPUTS) ---
st.sidebar.header("📋 Dados do Paciente")

patient_name = st.sidebar.text_input("Nome / ID do Paciente")
requester = st.sidebar.text_input("Médico Solicitante (CRM)")

# 1. Necessidade (Support Needed)
st.sidebar.markdown("### 1. Necessidade Atual (Suporte)")
need_option = st.sidebar.radio("Necessidade clínica principal", 
    [
        "1- Intervenção (Ventilação Mecânica, Drogas Vasoativas, Diálise Urgente)", 
        "2- Monitorização Intensiva (Alto risco de deterioração, pós-op complexo)"
    ],
    index=0
)
is_int_need = "1- Intervenção" in need_option



# Logic initialization (Default)
active_nodes = ["START", "EXCLUSION"]
priority_result = None
result_color = "gray"
result_text = "Aguardando avaliação..."
group = None
is_excluded = False
is_decompensated = False
is_terminal = False

# 2. Comorbidades (Chronic Disease)
st.sidebar.markdown("### 2. Comorbidades")
has_chronic = st.sidebar.radio("Existe alguma doença crônica? (neurológica, renal, cardíaca, pulmonar, hepática, oncológica)",
    ["Não", "Sim"],
    index=0
)

if has_chronic == "Sim":
    st.sidebar.markdown("#### Detalhes da Comorbidade")
    is_decompensated = st.sidebar.radio("Esta doença crônica apresenta descompensação ou fase avançada?",
        ["Não (Compensada)", "Sim (Descompensada/Avançada)"],
        index=0
    ) == "Sim (Descompensada/Avançada)"
    
    if is_decompensated:
        st.sidebar.markdown("#### Avaliação de Exclusão")
        is_terminal = st.sidebar.radio("É Doença terminal irreversível?",
            ["Não", "Sim"],
            index=0
        ) == "Sim"

# 3. Funcionalidade (Always Visible)
st.sidebar.markdown("### 3. Funcionalidade (Índice de Katz)")
st.sidebar.info("Domínios: Tomar banho, Vestir-se, Uso do vaso sanitário, Transferências, Continência, Alimentação")

katz_status = st.sidebar.selectbox("Classificação da Funcionalidade",
    [
        "A - Independente (Funcionalidade preservada)",
        "B/C/D - Dependência Parcial (Ajuda em algumas funções)",
        "E/F/G - Dependência Total (Ajuda em todas as funções)"
    ]
)

is_independent = "Independente" in katz_status
is_total_dep = "Dependência Total" in katz_status


# --- LOGIC ENGINE ---

if is_terminal:
    # Rule: Terminal Disease -> Priority 5
    is_excluded = True
    active_nodes.append("PRIORITY_5")
    priority_result = "PRIORIDADE 5"
    result_color = "purple"
    result_text = "Pacientes com doença em fase de terminalidade, ou moribundos, sem possibilidade de recuperação. Em geral, esses pacientes não são apropriados para admissão na UTI (exceto se forem potenciais doadores de órgãos). No entanto, seu ingresso pode ser justificado em caráter excepcional, considerando as peculiaridades do caso e condicionado ao critério do médico intensivista."

elif is_decompensated and is_total_dep:
    # Rule: Decompensated + Total Dependency -> Priority 5
    is_excluded = True
    active_nodes.append("PRIORITY_5")
    priority_result = "PRIORIDADE 5"
    result_color = "purple"
    result_text = "Pacientes com doença em fase de terminalidade, ou moribundos, sem possibilidade de recuperação. Em geral, esses pacientes não são apropriados para admissão na UTI (exceto se forem potenciais doadores de órgãos). No entanto, seu ingresso pode ser justificado em caráter excepcional, considerando as peculiaridades do caso e condicionado ao critério do médico intensivista. "

else:
    # Not Excluded
    active_nodes.append("PHYSIO")
    
    # Define Group (A vs B)
    # Group A: No Comorbidities OR (Chronic Compensated AND Independent)
    # Group B: Everyone else (Decompensated OR Dependent)
    
    if has_chronic == "Não":
        # No Chronic Disease
        if is_independent:
             group = "A (Robusto)"
        else:
             group = "B (Vulnerável)" # No chronic, but dependent (frail elderly?)
    else:
        # Has Chronic Disease
        if not is_decompensated and is_independent:
            group = "A (Robusto)"
        else:
            group = "B (Vulnerável)" # Decompensated OR Dependent
            
    if group == "A (Robusto)":
        active_nodes.append("GROUP_A")
        active_nodes.append("NEED_A")
    else:
        active_nodes.append("GROUP_B")
        active_nodes.append("NEED_B")


# Final Priority Calculation (if not excluded)
if not is_excluded and priority_result is None:
    if group == "A (Robusto)":
        if is_int_need:
            active_nodes.append("PRIORITY_1")
            priority_result = "PRIORIDADE 1"
            result_color = "#B22222" # Dark Red
            result_text = "Pacientes que necessitam de intervenções de suporte à vida, com alta probabilidade de recuperação e sem nenhuma limitação de suporte terapêutico."
        else:
            active_nodes.append("PRIORITY_2")
            priority_result = "PRIORIDADE 2"
            result_color = "#FFA500" # Orange
            result_text = "Pacientes que necessitam de monitorização intensiva, pelo alto risco de precisarem de intervenção imediata, e sem nenhuma limitação de suporte terapêutico. "
            
    elif group == "B (Vulnerável)":
        if is_int_need:
            active_nodes.append("PRIORITY_3")
            priority_result = "PRIORIDADE 3"
            result_color = "#32CD32" # Lime Green
            result_text = "Pacientes que necessitam de intervenções de suporte à vida, com baixa probabilidade de recuperação ou com limitação de intervenção terapêutica.  "
        else:
            active_nodes.append("PRIORITY_4")
            priority_result = "PRIORIDADE 4"
            result_color = "#1E90FF" # Blue
            result_text = " Pacientes que necessitam de monitorização intensiva, pelo alto risco de precisarem de intervenção imediata, mas com limitação de intervenção terapêutica. "

# --- MAIN DISPLAY ---

col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("Resultado da Análise")
    if priority_result:
        st.info(f"Paciente: {patient_name} | Solicitante: {requester}")
        
        st.markdown(f"""
        <div style="background-color: {result_color}; padding: 20px; border-radius: 10px; color: white; text-align: center;">
            <h1 style="color: white; margin: 0;">{priority_result}</h1>
            <p style="font-weight: bold; margin-top: 10px;">{result_text}</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### Justificativa do Sistema")
        if is_excluded:
            st.write("❌ Paciente atende aos critérios de exclusão (prognóstico reservado/terminalidade).")
        else:
            st.write(f"✅ Necessidade: **{'Intervenção' if is_int_need else 'Monitorização'}**")
            
        # Prepare data for PDF
        comorb_text = f"Doença Crônica: {has_chronic}"
        if has_chronic == "Sim":
            comorb_text += f"\nDescompensada: {'Sim' if is_decompensated else 'Não'}"
            if is_decompensated:
                comorb_text += f"\nTerminalidade: {'Sim' if is_terminal else 'Não'}"
                
        pdf_bytes = create_pdf(
            requester=requester,
            need=need_option,
            comorb_text=comorb_text,
            katz=katz_status,
            priority=priority_result,
            result_text=result_text
        )
        
        st.download_button(
            label="📄 Baixar Relatório PDF",
            data=pdf_bytes,
            file_name=f"priorizacao_{patient_name.replace(' ', '_') if patient_name else 'paciente'}.pdf",
            mime="application/pdf"
        )

with col2:
    st.subheader("Visualização do Fluxo")
    with st.spinner("Atualizando fluxograma..."):
        fig = draw_flowchart(active_nodes)
        st.pyplot(fig)

