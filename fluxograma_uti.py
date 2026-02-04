import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

def draw_flowchart(active_nodes=None):
    if active_nodes is None:
        active_nodes = []
    
    # Ensure START is always active if nothing else is specified, or handle externally
    # For visualization, we keep all visible but dim the inactive ones
    
    fig, ax = plt.subplots(figsize=(12, 10))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')

    # Cores Originais
    COLORS = {
        'START': {'fc': '#E6F3FF', 'ec': '#336699'},
        'EXCLUSION': {'fc': '#FFFACD', 'ec': '#DAA520'},
        'PRIORITY_5': {'fc': '#800080', 'ec': 'black', 'text': 'white'},
        'PHYSIO': {'fc': '#FFD700', 'ec': '#B8860B'},
        'GROUP_A': {'fc': '#90EE90', 'ec': '#006400'},
        'GROUP_B': {'fc': '#ADD8E6', 'ec': '#4682B4'},
        'NEED_A': {'fc': '#F5F5F5', 'ec': 'black'},
        'NEED_B': {'fc': '#F5F5F5', 'ec': 'black'},
        'PRIORITY_1': {'fc': '#B22222', 'ec': 'black', 'text': 'white'},
        'PRIORITY_2': {'fc': '#FFA500', 'ec': 'black'},
        'PRIORITY_3': {'fc': '#32CD32', 'ec': 'black'},
        'PRIORITY_4': {'fc': '#1E90FF', 'ec': 'black', 'text': 'white'},
    }

    def get_style(node_id):
        style = COLORS.get(node_id, {'fc': '#E0E0E0', 'ec': 'black'})
        
        # If active_nodes is not empty, check if this node is active
        # If active_nodes is empty, we might want to show everything as active (default view)
        is_active = (node_id in active_nodes) if active_nodes else True
        
        if not is_active:
            # Dim version
            return {
                'fc': '#F0F0F0', 
                'ec': '#D0D0D0', 
                'text_color': '#A0A0A0', 
                'alpha': 0.3
            }
        else:
            # Active version
            return {
                'fc': style.get('fc', '#E0E0E0'),
                'ec': style.get('ec', 'black'),
                'text_color': style.get('text', 'black'),
                'alpha': 1.0
            }

    # Função auxiliar para desenhar caixas
    def draw_box(x, y, width, height, text, node_id):
        style = get_style(node_id)
        
        box = mpatches.FancyBboxPatch((x - width/2, y - height/2), width, height,
                                      boxstyle="round,pad=0.02",
                                      fc=style['fc'], ec=style['ec'], alpha=style['alpha'])
        ax.add_patch(box)
        ax.text(x, y, text, ha='center', va='center', fontsize=9, wrap=True, 
                color=style['text_color'], fontweight='bold', alpha=style.get('alpha', 1.0))
        return x, y

    # Função auxiliar para desenhar setas
    def draw_arrow(x1, y1, x2, y2, text="", origin_node=None, target_node=None):
        # Determine if arrow should be "active"
        # Arrow is active if BOTH origin and target are active, OR if we strictly follow path logic
        # For simplicity: Arrow active if Both are in active_nodes (and active_nodes is not empty)
        
        is_active = True
        if active_nodes:
            is_active = (origin_node in active_nodes) and (target_node in active_nodes)
        
        color = '#404040' if is_active else '#E0E0E0'
        alpha = 1.0 if is_active else 0.3
        
        y_start = y1 - 0.04
        y_end = y2 + 0.04
        
        ax.annotate("", xy=(x2, y_end), xytext=(x1, y_start),
                    arrowprops=dict(arrowstyle="->", lw=1.5, color=color, alpha=alpha))
        if text:
            mid_x = (x1 + x2) / 2
            mid_y = (y1 + y2) / 2
            # Handle text box style too
            fc = "white" if is_active else "#FAFAFA"
            ec = "#CCCCCC" if is_active else "#EEEEEE"
            text_color = "black" if is_active else "#A0A0A0"
            
            ax.text(mid_x, mid_y, text, ha='center', va='center', fontsize=8, color=text_color,
                    bbox=dict(boxstyle="round", fc=fc, ec=ec, alpha=0.9 * alpha))

    # --- NÓS DO FLUXOGRAMA ---

    # Nível 1: Início
    x1, y1 = 0.5, 0.95
    draw_box(x1, y1, 0.4, 0.08, "PACIENTE COM INDICAÇÃO DE UTI\nAvaliação Inicial", "START")

    # Nível 2: Decisão de Exclusão
    x2, y2 = 0.5, 0.80
    draw_box(x2, y2, 0.5, 0.1, "Critério de Exclusão?\n(Doença terminal/avançada OU\nDependência total + Descompensações)", "EXCLUSION")

    draw_arrow(x1, y1, x2, y2, origin_node="START", target_node="EXCLUSION")

    # Nível 2b: Prioridade 5 (Ramo SIM)
    x2_yes, y2_yes = 0.85, 0.65
    draw_box(x2_yes, y2_yes, 0.18, 0.1, "PRIORIDADE 5\n(Paliativo/\nInapropriado)", "PRIORITY_5")
    
    # Seta curva para o SIM
    # Manual check for arc arrow
    arc_active = ("EXCLUSION" in active_nodes and "PRIORITY_5" in active_nodes) if active_nodes else True
    arc_color = '#404040' if arc_active else '#E0E0E0'
    arc_alpha = 1.0 if arc_active else 0.3
    
    ax.annotate("", xy=(x2_yes, y2_yes + 0.05), xytext=(x2 + 0.25, y2),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=-0.2", color=arc_color, alpha=arc_alpha))
    
    # SIM text
    sim_alpha = 1.0 if arc_active else 0.3
    sim_ec = "none" if arc_active else "none" # or simplified box
    ax.text(0.75, 0.75, "SIM", ha='center', fontsize=9, alpha=sim_alpha, bbox=dict(fc='white', ec=sim_ec, alpha=sim_alpha))


    # Nível 3: Perfil Fisiológico (Ramo NÃO)
    x3, y3 = 0.35, 0.65
    draw_box(x3, y3, 0.4, 0.1, "Perfil Fisiológico & Comorbidades?", "PHYSIO")
    
    # Seta curva para o NÃO
    no_active = ("EXCLUSION" in active_nodes and "PHYSIO" in active_nodes) if active_nodes else True
    no_color = '#404040' if no_active else '#E0E0E0'
    no_alpha = 1.0 if no_active else 0.3

    ax.annotate("", xy=(x3, y3 + 0.05), xytext=(x2 - 0.1, y2 - 0.05),
                arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0.1", color=no_color, alpha=no_alpha))
    
    no_text_alpha = 1.0 if no_active else 0.3
    ax.text(0.38, 0.75, "NÃO", ha='center', fontsize=9, alpha=no_text_alpha, bbox=dict(fc='white', ec='none', alpha=no_text_alpha))

    # Nível 4: Definição dos Grupos
    # Grupo A
    x4a, y4a = 0.15, 0.45
    draw_box(x4a, y4a, 0.28, 0.12, "GRUPO A (Robusto)\n- Sem comorbidades\n- OU Compensado + Independente", "GROUP_A")
    draw_arrow(x3, y3, x4a, y4a + 0.06, "", origin_node="PHYSIO", target_node="GROUP_A")

    # Grupo B
    x4b, y4b = 0.55, 0.45
    draw_box(x4b, y4b, 0.28, 0.12, "GRUPO B (Vulnerável)\n- Crônico descompensado\n- Funcionalidade Preservada/Parcial", "GROUP_B")
    draw_arrow(x3, y3, x4b, y4b + 0.06, "", origin_node="PHYSIO", target_node="GROUP_B")

    # Nível 5: Tipo de Necessidade
    # Necessidade A
    x5a, y5a = 0.15, 0.25
    draw_box(x5a, y5a, 0.2, 0.08, "Qual a necessidade?", "NEED_A")
    draw_arrow(x4a, y4a, x5a, y5a, "", origin_node="GROUP_A", target_node="NEED_A")

    # Necessidade B
    x5b, y5b = 0.55, 0.25
    draw_box(x5b, y5b, 0.2, 0.08, "Qual a necessidade?", "NEED_B")
    draw_arrow(x4b, y4b, x5b, y5b, "", origin_node="GROUP_B", target_node="NEED_B")

    # Nível 6: Prioridades Finais
    # P1 (A -> Intervenção)
    x6_p1, y6_p1 = 0.05, 0.08
    draw_box(x6_p1, y6_p1, 0.12, 0.08, "PRIORIDADE 1\n(Máxima)", "PRIORITY_1")
    draw_arrow(x5a, y5a, x6_p1, y6_p1 + 0.04, "Intervenção", origin_node="NEED_A", target_node="PRIORITY_1")

    # P2 (A -> Monitorização)
    x6_p2, y6_p2 = 0.25, 0.08
    draw_box(x6_p2, y6_p2, 0.12, 0.08, "PRIORIDADE 2", "PRIORITY_2")
    draw_arrow(x5a, y5a, x6_p2, y6_p2 + 0.04, "Monitorização", origin_node="NEED_A", target_node="PRIORITY_2")

    # P3 (B -> Intervenção)
    x6_p3, y6_p3 = 0.45, 0.08
    draw_box(x6_p3, y6_p3, 0.12, 0.08, "PRIORIDADE 3", "PRIORITY_3")
    draw_arrow(x5b, y5b, x6_p3, y6_p3 + 0.04, "Intervenção", origin_node="NEED_B", target_node="PRIORITY_3")

    # P4 (B -> Monitorização)
    x6_p4, y6_p4 = 0.65, 0.08
    draw_box(x6_p4, y6_p4, 0.12, 0.08, "PRIORIDADE 4", "PRIORITY_4")
    draw_arrow(x5b, y5b, x6_p4, y6_p4 + 0.04, "Monitorização", origin_node="NEED_B", target_node="PRIORITY_4")

    plt.title("Algoritmo de Priorização de Vaga em UTI - Visualizador", fontsize=16, fontweight='bold', pad=20)
    return fig

if __name__ == "__main__":
    # Teste rápido
    active = ['START', 'EXCLUSION', 'PHYSIO', 'GROUP_A', 'NEED_A', 'PRIORITY_1']
    fig = draw_flowchart(active)
    plt.show()
