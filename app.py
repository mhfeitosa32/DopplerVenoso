import streamlit as st

# ESTA DEVE SER A PRIMEIRA LINHA DO CÓDIGO
st.set_option('server.port', 7860)
st.set_option('server.address', '0.0.0.0')

def main():
    # Configuração da Página (Sempre depois do set_option da porta)
    st.set_page_config(page_title="Gerador de Laudo Venoso", layout="wide")
    st.title("📝 Gerador de Laudo - Eco-Doppler Venoso")

    # 1. LATERALIDADE
    st.header("1. Lateralidade")
    lat = st.radio("Selecione o membro:", ["Direito", "Esquerdo"], horizontal=True)

    st.divider()

    # 2. SISTEMAS
    st.header("2. Sistemas")

    # 2.1 PROFUNDO
    st.subheader("2.1 Profundo")
    status_profundo = st.radio("O sistema profundo está normal?", ["Normal", "Não"], horizontal=True)
    
    veias_alt = []
    tipo_alt = ""
    if status_profundo == "Não":
        veias_alt = st.multiselect(
            "Selecione a(s) veia(s) alterada(s):",
            ["Femoral comum", "Femoral superficial", "Femoral profunda", "Poplítea", "Tibiais", "Fibulares", "Musculares da panturrilha"]
        )
        tipo_alt = st.selectbox("Tipo de alteração:", 
            ["Trombose Aguda", "Trombose Crônica Não Recanalizada", "Trombose Crônica Parcialmente Recanalizada"])

    # 2.2 SUPERFICIAL
    st.subheader("2.2 Superficial")
    st.markdown("**Veia Safena Magna**")
    c1, c2, c3 = st.columns(3)
    m_magna_crossa = c1.text_input("Medida na Crossa (cm)", value="xxx")
    m_magna_coxa = c2.text_input("Medida na Coxa (cm)", value="xxx")
    m_magna_perna = c3.text_input("Medida na Perna (cm)", value="xxx")

    st.markdown("**Veia Safena Parva**")
    m_parva = st.text_input("Medida na Perna Proximal (cm)", value="xxx")

    st.divider()

    # 3. PERFURANTES
    st.header("3. Perfurantes")
    tem_perf = st.radio("Existem perfurantes insuficientes?", ["Não", "Sim"], horizontal=True)
    if 'perf_list' not in st.session_state: st.session_state.perf_list = []

    if tem_perf == "Sim":
        col1, col2, col3, col4 = st.columns(4)
        dist = col1.text_input("3.1 Distância (cm)")
        ref = col2.selectbox("3.2 Referência", ["Planta do pé", "Junção safenofemoral", "Interlinha do joelho"])
        loc = col3.selectbox("3.3 Localização", ["Coxa", "Perna"])
        face = col4.selectbox("3.3 Face", ["Medial", "Lateral", "Anterior", "Posterior"])

        if st.button("➕ Adicionar Perfurante"):
            if dist:
                info = f"- Insuficiente localizada a {dist} cm da {ref.lower()}, na face {face.lower()} da {loc.lower()}."
                st.session_state.perf_list.append(info)
        
        for p in st.session_state.perf_list: st.write(p)
        if st.button("🗑️ Limpar"): 
            st.session_state.perf_list = []
            st.rerun()

    # --- LÓGICA DE CONSTRUÇÃO DO TEXTO ---
    header_profundo = "Sistema profundo (Veias femoral comum, superficial e profunda; poplítea, tibiais, fibulares e musculares da panturrilha):"
    linha_pervia = "Veias tronculares pérvias, ausência de refluxo às manobras provocativas."
    linha_fluxo = "Fluxo espontâneo e fásico com a respiração."
    
    if status_profundo == "Não" and veias_alt:
        linha_comp_base = "Ausência de compressão extrínseca ou dilatação."
        v_str = ", ".join(veias_alt[:-1]) + " e " + veias_alt[-1] if len(veias_alt) > 1 else veias_alt[0]
        plural = "s" if len(veias_alt) > 1 else ""
        comp_plural = "veis" if len(veias_alt) > 1 else "vel"
        artigo = "das veias" if len(veias_alt) > 1 else "da veia"
        
        if tipo_alt == "Trombose Aguda":
            detalhe = f"\nVeia{plural} {v_str} de calibre{plural} aumentado{plural}, com material hipoecogênico no interior, não compressí{comp_plural}, e sem fluxo detectável ao estudo Doppler."
            imp_prof = f"- Sinais de trombose venosa profunda aguda {artigo} {v_str}."
        elif tipo_alt == "Trombose Crônica Não Recanalizada":
            detalhe = f"\nVeia{plural} {v_str} de calibre{plural} levemente aumentado{plural}, com material hiperecogênico no interior, aderido à parede do vaso, não compressí{comp_plural}, com discretos sinais de recanalização."
            imp_prof = f"- Sinais de trombose venosa profunda de aspecto subagudo/crônico não recanalizadas {artigo} {v_str}."
        else: # Parcialmente Recanalizada
            detalhe = f"\nVeia{plural} {v_str} de calibre{plural} levemente reduzido{plural} com material hiperecogênico e traves no interior, parcialmente compressí{comp_plural}, de paredes espessas e com sinais de recanalização parcial."
            imp_prof = f"- Sinais de trombose venosa profunda crônica parcialmente recanalizada {artigo} {v_str}."
        
        txt_profundo = f"{header_profundo}\n{linha_pervia}\n{linha_comp_base}\n{linha_fluxo}{detalhe}"
    else:
        txt_profundo = f"{header_profundo}\n{linha_pervia}\nAusência de compressão extrínseca, dilatação ou trombos.\n{linha_fluxo}"
        imp_prof = "- Sistema profundo pérvio e competente."

    txt_perf = "\n".join(st.session_state.perf_list)
    imp_perf = "- Perfurante insuficiente." if st.session_state.perf_list else ""

    # --- RENDERIZAÇÃO FINAL ---
    st.divider()
    laudo = f"""ECO-DOPPLER VENOSO DE MEMBRO INFERIOR {lat.upper()}

METODOLOGIA:  Exame realizado em modo bidimensional com transdutor linear multifrequencial.

{txt_profundo}

Sistema superficial:
Veia safena magna pérvia e competente em todo trajeto.
Mede {m_magna_crossa} cm (crossa), {m_magna_coxa} cm (coxa) e {m_magna_perna} cm (perna).

Veia safena parva pérvia e competente em todo trajeto
Mede {m_parva} cm (perna proximal).

Varizes superficiais conforme ectoscopia.

Perfurantes:
{txt_perf if txt_perf else "Ausência de perfurantes insuficientes."}

IMPRESSÃO DIAGNÓSTICA:
{imp_prof}
- Veia safena magna pérvia e competente em todo trajeto.
- Veia safena parva pérvia e competente em todo trajeto.
- Varizes superficiais conforme ectoscopia.
{imp_perf}"""

    st.text_area("Copie o laudo abaixo:", value=laudo, height=600)

if __name__ == "__main__":
    main()