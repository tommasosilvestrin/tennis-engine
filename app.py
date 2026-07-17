import streamlit as st
import json
import os
import math
import re

# ==========================================
# CONFIGURAZIONE E FUNZIONI DI BASE
# ==========================================
st.set_page_config(page_title="Tennis Engine", page_icon="🎾", layout="wide")

FILE_DATI = "data/processed/database_tennis.json"
os.makedirs("data/processed", exist_ok=True)

def carica_db():
    if os.path.exists(FILE_DATI):
        with open(FILE_DATI, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"tornei": {}}

def salva_db(db):
    with open(FILE_DATI, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=4, ensure_ascii=False)

def nome_turno(num_match_nel_turno):
    if num_match_nel_turno == 1: return "Finale"
    if num_match_nel_turno == 2: return "Semifinali"
    if num_match_nel_turno == 4: return "Quarti di Finale"
    if num_match_nel_turno == 8: return "Ottavi di Finale"
    return f"Turno dei {num_match_nel_turno * 2}"

def determina_vincitore(punteggio, p1, p2):
    set_p1, set_p2 = 0, 0
    try:
        sets = punteggio.strip().split()
        for s in sets:
            s_clean = s.split('(')[0] if '(' in s else s
            g1, g2 = map(int, s_clean.split('-'))
            if g1 > g2: set_p1 += 1
            elif g2 > g1: set_p2 += 1
            
        if set_p1 > set_p2: return p1
        elif set_p2 > set_p1: return p2
        else: return None 
    except:
        return None

def formatta_giocatore(nome_raw):
    nome = nome_raw.strip()
    if nome.lower() == "bye": return "Bye"
    match = re.match(r'^[\(\[]?(\d+)[\)\]]?\s*[-]?\s*(.+)', nome)
    if match: return f"[{match.group(1)}] {match.group(2)}"
    return nome

def nome_puro(nome_formattato):
    """Rimuove la testa di serie per la ricerca (es. '[1] Sinner' -> 'Sinner')"""
    return re.sub(r'^\[\d+\]\s*', '', nome_formattato).strip()

def avanza_giocatore(tabellone, turno_attuale, match_id, vincitore):
    turno_successivo = f"T{turno_attuale + 1}"
    if turno_successivo in tabellone:
        next_match_id = match_id // 2
        posizione = match_id % 2 
        if posizione == 0:
            tabellone[turno_successivo][next_match_id]["p1"] = vincitore
        else:
            tabellone[turno_successivo][next_match_id]["p2"] = vincitore

# ==========================================
# MENU LATERALE
# ==========================================
st.sidebar.title("🎾 Gestione Tennis")
menu = st.sidebar.radio(
    "Operazioni:",
    [
        "🏆 Nuovo Torneo", 
        "➕ Inserisci Partita", 
        "👁️ Dettagli torneo",
        "🔍 Statistiche Giocatore",
        "🤝 Head to Head",
        "📈 Race",
        "🌍 Ranking Mondiale"
    ]
)
st.sidebar.markdown("---")

# Funzione per il calcolo dei punti ATP e WTA
def calcola_punti(circuito, categoria, partecipanti, livello_raggiunto):
    if circuito == "ATP":
        if categoria == "Slam":
            pts = {"Vincitore": 2000, "Finale": 1300, "Semifinali": 800, "Quarti di Finale": 400, "Ottavi di Finale": 200, "Turno dei 32": 100, "Turno dei 64": 50, "Turno dei 128": 10}
        elif categoria == "Finals":
            pts = {"Vincitore": 1500, "Finale": 1000, "Semifinali": 400, "Quarti di Finale": 200}
        elif categoria == "1000":
            if partecipanti > 64: # 96D
                pts = {"Vincitore": 1000, "Finale": 650, "Semifinali": 400, "Quarti di Finale": 200, "Ottavi di Finale": 100, "Turno dei 32": 50, "Turno dei 64": 30, "Turno dei 128": 10}
            else: # 56D
                pts = {"Vincitore": 1000, "Finale": 650, "Semifinali": 400, "Quarti di Finale": 200, "Ottavi di Finale": 100, "Turno dei 32": 50, "Turno dei 64": 10}
        elif categoria == "500":
            if partecipanti > 32:
                pts = {"Vincitore": 500, "Finale": 330, "Semifinali": 200, "Quarti di Finale": 100, "Ottavi di Finale": 50, "Turno dei 32": 25, "Turno dei 64": 0}
            else:
                pts = {"Vincitore": 500, "Finale": 330, "Semifinali": 200, "Quarti di Finale": 100, "Ottavi di Finale": 50, "Turno dei 32": 0}
        elif categoria == "250":
            if partecipanti > 32:
                pts = {"Vincitore": 250, "Finale": 165, "Semifinali": 100, "Quarti di Finale": 50, "Ottavi di Finale": 25, "Turno dei 32": 13, "Turno dei 64": 0}
            else:
                pts = {"Vincitore": 250, "Finale": 165, "Semifinali": 100, "Quarti di Finale": 50, "Ottavi di Finale": 25, "Turno dei 32": 0}
        else: # Challenger
            pts = {"Vincitore": 100, "Finale": 50, "Semifinali": 25, "Quarti di Finale": 12, "Ottavi di Finale": 6, "Turno dei 32": 0, "Turno dei 64": 0, "Turno dei 128": 0}
            
    else: # WTA
        if categoria == "Slam":
            pts = {"Vincitore": 2000, "Finale": 1300, "Semifinali": 780, "Quarti di Finale": 430, "Ottavi di Finale": 240, "Turno dei 32": 130, "Turno dei 64": 70, "Turno dei 128": 10}
        elif categoria == "Finals":
            pts = {"Vincitore": 1500, "Finale": 1000, "Semifinali": 400, "Quarti di Finale": 200}
        elif categoria == "1000":
            if partecipanti > 64: # 96D
                pts = {"Vincitore": 1000, "Finale": 650, "Semifinali": 390, "Quarti di Finale": 215, "Ottavi di Finale": 120, "Turno dei 32": 65, "Turno dei 64": 35, "Turno dei 128": 10}
            else: # 56D
                pts = {"Vincitore": 1000, "Finale": 650, "Semifinali": 390, "Quarti di Finale": 215, "Ottavi di Finale": 120, "Turno dei 32": 65, "Turno dei 64": 10}
        elif categoria == "500":
            if partecipanti > 32:
                pts = {"Vincitore": 500, "Finale": 325, "Semifinali": 195, "Quarti di Finale": 108, "Ottavi di Finale": 60, "Turno dei 32": 32, "Turno dei 64": 1}
            else:
                pts = {"Vincitore": 500, "Finale": 325, "Semifinali": 195, "Quarti di Finale": 108, "Ottavi di Finale": 60, "Turno dei 32": 1}
        elif categoria == "250":
            if partecipanti > 32:
                pts = {"Vincitore": 250, "Finale": 163, "Semifinali": 98, "Quarti di Finale": 54, "Ottavi di Finale": 30, "Turno dei 32": 15, "Turno dei 64": 1}
            else:
                pts = {"Vincitore": 250, "Finale": 163, "Semifinali": 98, "Quarti di Finale": 54, "Ottavi di Finale": 30, "Turno dei 32": 1}
        else: # Eventuali Categorie inferiori per fallback (es. se scegli "Challenger" in un torneo WTA)
            pts = {"Vincitore": 125, "Finale": 81, "Semifinali": 49, "Quarti di Finale": 27, "Ottavi di Finale": 15, "Turno dei 32": 1, "Turno dei 64": 0, "Turno dei 128": 0}

    return pts.get(livello_raggiunto, 0)

db = carica_db()

# ==========================================
# 1. NUOVO TORNEO E CREAZIONE TABELLONE
# ==========================================
if menu == "🏆 Nuovo Torneo":
    st.title("Crea un Nuovo Torneo")
    
    num_partecipanti = st.selectbox("Numero Partecipanti", [32, 64, 128])
    
    with st.form("form_torneo"):
        col1, col2, col3 = st.columns([1, 2, 1])
        anno = col1.number_input("Anno", min_value=2000, max_value=2100, value=2026, step=1)
        nome_torneo_base = col2.text_input("Nome Torneo")
        superficie = col3.selectbox("Superficie", ["Cemento", "Terra Rossa", "Erba"])
        
        col4, col5 = st.columns(2)
        circuito = col4.selectbox("Circuito", ["ATP", "WTA"])
        categoria = col5.selectbox("Categoria", ["Slam", "Finals", "1000", "500", "250"])
        
        st.markdown("### Inserimento Giocatori")
        
        giocatori_input = st.text_area(
            "Elenco Giocatori (uno per riga)", 
            value="", 
            placeholder="Esempio:\n1 Sinner\nBye\n2 Alcaraz\n...", 
            height=300
        )
        
        if st.form_submit_button("Crea Torneo e Tabellone"):
            giocatori = [formatta_giocatore(g) for g in giocatori_input.split('\n') if g.strip()]
            
            # --- MODIFICA QUI ---
            # Aggiunto il circuito alla chiave per evitare conflitti tra tornei omonimi ATP e WTA
            nome_univoco = f"{nome_torneo_base.strip()} ({anno}) - {circuito}"
            # --------------------
            
            if len(giocatori) != num_partecipanti:
                st.error(f"Errore: Hai inserito {len(giocatori)} giocatori, il tabellone richiede {num_partecipanti} partecipanti.")
            elif not nome_torneo_base:
                st.error("Inserisci un nome per il torneo!")
            elif nome_univoco in db["tornei"]:
                st.error(f"Il torneo '{nome_univoco}' esiste già!")
            else:
                num_turni = int(math.log2(num_partecipanti))
                tabellone = {}
                
                match_t1 = []
                for i in range(0, num_partecipanti, 2):
                    match_t1.append({"id": i//2, "p1": giocatori[i], "p2": giocatori[i+1], "score": "", "winner": None})
                tabellone["T1"] = match_t1
                
                for t in range(2, num_turni + 1):
                    num_match = num_partecipanti // (2 ** t)
                    match_tx = []
                    for i in range(num_match):
                        match_tx.append({"id": i, "p1": "TBD", "p2": "TBD", "score": "", "winner": None})
                    tabellone[f"T{t}"] = match_tx
                
                for m in tabellone["T1"]:
                    p1_bye = m["p1"] == "Bye"
                    p2_bye = m["p2"] == "Bye"
                    if p1_bye and not p2_bye:
                        m["winner"] = m["p2"]
                        m["score"] = "Walkover"
                        avanza_giocatore(tabellone, 1, m["id"], m["p2"])
                    elif p2_bye and not p1_bye:
                        m["winner"] = m["p1"]
                        m["score"] = "Walkover"
                        avanza_giocatore(tabellone, 1, m["id"], m["p1"])
                    elif p1_bye and p2_bye:
                        m["winner"] = "Bye"
                        avanza_giocatore(tabellone, 1, m["id"], "Bye")

                db["tornei"][nome_univoco] = {
                    "anno": anno,
                    "nome_base": nome_torneo_base,
                    "superficie": superficie,
                    "circuito": circuito,
                    "categoria": categoria,
                    "partecipanti": num_partecipanti,
                    "num_turni": num_turni,
                    "tabellone": tabellone,
                    "vincitore_assoluto": None
                }
                salva_db(db)
                st.success(f"Torneo '{nome_univoco}' creato!")

# ==========================================
# 2. INSERISCI PARTITA 
# ==========================================
elif menu == "➕ Inserisci Partita":
    st.title("Inserisci Risultato Partita")
    
    if not db["tornei"]:
        st.warning("Nessun torneo disponibile. Creane uno prima.")
    else:
        # Filtro per Anno
        anni_disponibili = sorted(list(set([t.get("anno", 2026) for t in db["tornei"].values()])), reverse=True)
        anno_sel = st.selectbox("1️⃣ Seleziona Anno", anni_disponibili)
        
        # Filtra i tornei in base all'anno scelto E mostra SOLO i tornei NON conclusi (senza vincitore assoluto)
        tornei_anno = {k: v for k, v in db["tornei"].items() if v.get("anno", 2026) == anno_sel and v.get("vincitore_assoluto") is None}
        
        if not tornei_anno:
            st.success("Tutti i tornei di questo anno sono già stati conclusi!")
        else:
            torneo_sel = st.selectbox(
                "2️⃣ Seleziona Torneo (Solo non conclusi)", 
                list(tornei_anno.keys()), 
                format_func=lambda x: f"{tornei_anno[x].get('nome_base', x)} ({tornei_anno[x].get('circuito', '')})"
            )
            t_data = tornei_anno[torneo_sel]
            
            partite_giocabili = []
            for turno, matches in t_data["tabellone"].items():
                for m in matches:
                    if m["p1"] not in ["TBD", "Bye"] and m["p2"] not in ["TBD", "Bye"] and m["winner"] is None:
                        partite_giocabili.append((turno, m))
                        
            if not partite_giocabili:
                st.success("Tutte le partite disponibili di questo torneo sono state giocate! (Attendi i turni precedenti)")
            else:
                opzioni_partite = {f"{turno} - Match {m['id']+1}: {m['p1']} vs {m['p2']}": (turno, m) for turno, m in partite_giocabili}
                partita_sel = st.selectbox("3️⃣ Seleziona la partita da aggiornare", list(opzioni_partite.keys()))
                turno_target, match_target = opzioni_partite[partita_sel]
                
                st.markdown(f"### {match_target['p1']} 🆚 {match_target['p2']}")
                
                is_ritiro = st.checkbox("C'è stato un ritiro? (Walkover / Match in corso)")
                
                # Funzione trigger che si attiva quando si preme INVIO nella barra di testo
                def trigger_salvataggio():
                    st.session_state.salva_match_trigger = True

                if "salva_match_trigger" not in st.session_state:
                    st.session_state.salva_match_trigger = False
                
                # Chiave dinamica: cambia per ogni partita, così il campo si svuota automaticamente
                input_key = f"score_input_{torneo_sel}_{turno_target}_{match_target['id']}"
                punteggio_input = ""
                
                if is_ritiro:
                    giocatore_ritirato = st.selectbox("Chi si è ritirato?", [match_target["p1"], match_target["p2"]])
                    quando_ritiro = st.radio("Quando è avvenuto il ritiro?", ["Prima della partita (Walkover)", "Durante la partita"])
                    if quando_ritiro == "Durante la partita":
                        punteggio_input = st.text_input("Punteggio parziale al momento del ritiro (es. 6-4 2-1)", key=input_key, on_change=trigger_salvataggio)
                else:
                    punteggio_input = st.text_input("Inserisci punteggio finale (es. 6-4 4-6 7-6)", key=input_key, on_change=trigger_salvataggio)
                
                # Script JS invisibile per forzare il focus sulla barra di testo non appena compare
                st.components.v1.html(
                    """
                    <script>
                    const focusInput = () => {
                        const inputs = window.parent.document.querySelectorAll('input[type="text"]');
                        for (let i = 0; i < inputs.length; i++) {
                            const label = inputs[i].getAttribute('aria-label');
                            if (label && (label.includes('Inserisci punteggio finale') || label.includes('Punteggio parziale'))) {
                                inputs[i].focus();
                                break;
                            }
                        }
                    };
                    focusInput();
                    setTimeout(focusInput, 150);
                    </script>
                    """,
                    height=0
                )
                
                btn_salva = st.button("💾 Salva Risultato (o premi Invio)")
                
                # Il salvataggio parte se clicchi il bottone OPPURE se hai premuto Invio nel campo di testo
                if btn_salva or st.session_state.salva_match_trigger:
                    st.session_state.salva_match_trigger = False # Reset immediato del trigger
                    
                    vincitore, score_finale = None, ""
                    if is_ritiro:
                        vincitore = match_target["p2"] if giocatore_ritirato == match_target["p1"] else match_target["p1"]
                        score_finale = "Walkover" if quando_ritiro == "Prima della partita (Walkover)" else f"{punteggio_input} Rit." if punteggio_input.strip() else "Rit."
                    else:
                        if punteggio_input.strip():
                            vincitore = determina_vincitore(punteggio_input, match_target["p1"], match_target["p2"])
                            score_finale = punteggio_input
                        else:
                            st.error("Inserisci il punteggio!")
                    
                    if vincitore:
                        match_target["score"] = score_finale
                        match_target["winner"] = vincitore
                        turno_num = int(turno_target.replace("T", ""))
                        avanza_giocatore(t_data["tabellone"], turno_num, match_target["id"], vincitore)
                        
                        if f"T{turno_num + 1}" not in t_data["tabellone"]:
                            t_data["vincitore_assoluto"] = vincitore
                            st.balloons()
                            st.success(f"🏆 {vincitore} ha vinto il torneo!")
                            
                        salva_db(db)
                        st.success(f"Risultato salvato! {vincitore} avanza al turno successivo.")
                        st.rerun()
                    elif punteggio_input.strip() and not is_ritiro:
                        st.error("Formato punteggio non valido o impossibile determinare il vincitore.")

# ==========================================
# 3. VISUALIZZA TABELLONE
# ==========================================
elif menu == "👁️ Dettagli torneo":
    st.title("Tabellone Torneo")
    
    if not db["tornei"]:
        st.warning("Nessun torneo disponibile.")
    else:
        anni_disponibili = sorted(list(set([t.get("anno", 2026) for t in db["tornei"].values()])), reverse=True)
        
        # Filtri primari sulla stessa riga
        col_f1, col_f2 = st.columns(2)
        anno_sel = col_f1.selectbox("1️⃣ Seleziona Anno", anni_disponibili)
        circuito_sel = col_f2.selectbox("2️⃣ Seleziona Circuito", ["Tutti", "ATP", "WTA"])
        
        # Filtra i tornei in base all'anno E al circuito scelto
        tornei_filtrati = {
            k: v for k, v in db["tornei"].items() 
            if v.get("anno", 2026) == anno_sel and (circuito_sel == "Tutti" or v.get("circuito", "") == circuito_sel)
        }
        
        if not tornei_filtrati:
            st.info("Nessun torneo trovato per questo anno e circuito.")
        else:
            # AGGIUNTA OPZIONE VUOTA DI DEFAULT
            opzioni_tornei = [""] + list(tornei_filtrati.keys())
            
            def format_torneo(x):
                if x == "": return "--- Seleziona un torneo ---"
                return f"{tornei_filtrati[x].get('nome_base', x)} - {tornei_filtrati[x].get('categoria', '')} ({tornei_filtrati[x].get('circuito', '')})"
            
            torneo_sel = st.selectbox(
                "3️⃣ Seleziona Torneo", 
                opzioni_tornei, 
                format_func=format_torneo
            )
            
            # IL TABELLONE VIENE GENERATO SOLO SE È STATO SCELTO UN TORNEO
            if torneo_sel != "":
                t_data = tornei_filtrati[torneo_sel]
                
                # GENERAZIONE DINAMICA DEI TURNI IN BASE ALLA GRANDEZZA DEL TORNEO
                opzioni_turni = ["Tabellone Completo"]
                mappa_turni = {}
                for t in range(1, t_data["num_turni"] + 1):
                    turno_key = f"T{t}"
                    matches_in_turno = len(t_data["tabellone"][turno_key])
                    nome_t = nome_turno(matches_in_turno)
                    opzioni_turni.append(nome_t)
                    mappa_turni[nome_t] = turno_key
                    
                turno_sel = st.selectbox("4️⃣ Seleziona Visualizzazione", opzioni_turni)
                
                st.markdown("---")
                st.subheader(f"🎾 {t_data.get('nome_base', torneo_sel)} {t_data.get('anno', '')} ({t_data['categoria']} {t_data.get('superficie', '')})")
                if t_data["vincitore_assoluto"]:
                    st.success(f"🏆 VINCITORE: **{t_data['vincitore_assoluto']}**")
                
                # SCELTA TRA VISUALIZZAZIONE AD ALBERO E VISUALIZZAZIONE A ELENCO
                if turno_sel == "Tabellone Completo":
                    html_str = ""
                    html_str += "<style>"
                    html_str += ".bracket-wrapper { display: flex; flex-direction: row; width: 100%; overflow-x: auto; padding-bottom: 20px; font-family: sans-serif; min-height: 600px; }"
                    html_str += ".round-column { display: flex; flex-direction: column; flex: 1; min-width: 240px; margin: 0 10px; }"
                    html_str += ".round-header { text-align: center; font-weight: bold; margin-bottom: 20px; color: gray; height: 25px; }"
                    html_str += ".matches-container { display: flex; flex-direction: column; flex: 1; }"
                    html_str += ".match-slot { display: flex; flex-direction: column; justify-content: center; flex: 1; padding: 4px 0; }"
                    html_str += ".match-card { border: 1px solid rgba(128, 128, 128, 0.4); border-radius: 6px; padding: 6px 10px; background: rgba(128, 128, 128, 0.1); box-shadow: 0 2px 4px rgba(0,0,0,0.05); width: 100%; }"
                    html_str += ".player-row { display: flex; justify-content: space-between; align-items: center; padding: 4px 0; font-size: 0.88em; }"
                    html_str += ".player-name { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }"
                    html_str += ".player-score { font-weight: bold; color: #666; font-size: 0.9em; margin-left: 10px; white-space: nowrap; }"
                    html_str += ".winner { font-weight: bold; color: #1f77b4; }"
                    html_str += ".border-bottom { border-bottom: 1px solid rgba(128, 128, 128, 0.2); }"
                    html_str += "</style>"
                    
                    html_str += '<div class="bracket-wrapper">'
                    
                    num_turni = t_data["num_turni"]
                    for t in range(1, num_turni + 1):
                        turno_key = f"T{t}"
                        matches = t_data["tabellone"][turno_key]
                        
                        html_str += '<div class="round-column">'
                        html_str += f'<div class="round-header">{nome_turno(len(matches))}</div>'
                        html_str += '<div class="matches-container">'
                        
                        for m in matches:
                            p1_is_winner = (m["winner"] == m["p1"] and m["winner"] not in ["TBD", "Bye"])
                            p2_is_winner = (m["winner"] == m["p2"] and m["winner"] not in ["TBD", "Bye"])
                            
                            c1 = "winner" if p1_is_winner else ""
                            c2 = "winner" if p2_is_winner else ""
                            score_str = m["score"] if m["score"] else ""
                            
                            html_str += '<div class="match-slot">'
                            html_str += '<div class="match-card">'
                            html_str += f'<div class="player-row border-bottom {c1}">'
                            html_str += f'<span class="player-name" title="{m["p1"]}">{m["p1"]}</span>'
                            html_str += '</div>'
                            html_str += f'<div class="player-row {c2}">'
                            html_str += f'<span class="player-name" title="{m["p2"]}">{m["p2"]}</span>'
                            html_str += f'<span class="player-score">{score_str}</span>'
                            html_str += '</div></div></div>'
                            
                        html_str += '</div></div>'
                    html_str += '</div>'
                    st.markdown(html_str, unsafe_allow_html=True)
                    
                else:
                    # VISUALIZZAZIONE A ELENCO PER UN SINGOLO TURNO
                    st.markdown(f"#### 📍 {turno_sel}")
                    turno_key = mappa_turni[turno_sel]
                    matches = t_data["tabellone"][turno_key]
                    
                    for m in matches:
                        p1_is_winner = (m["winner"] == m["p1"] and m["winner"] not in ["TBD", "Bye"])
                        p2_is_winner = (m["winner"] == m["p2"] and m["winner"] not in ["TBD", "Bye"])
                        
                        p1_str = f"**{m['p1']}** ✅" if p1_is_winner else m['p1']
                        p2_str = f"**{m['p2']}** ✅" if p2_is_winner else m['p2']
                        score_str = f" **[{m['score']}]**" if m['score'] else ""
                        
                        if m['p1'] == "TBD" and m['p2'] == "TBD":
                            st.write("↳ ⏳ *Match in attesa di definizione*")
                        else:
                            st.write(f"↳ 🎾 {p1_str} vs {p2_str}{score_str}")
                    st.write("")
            else:
                st.info("Seleziona un torneo dal menu a tendina per visualizzarne i dettagli e le partite.")

# ==========================================
# 4. STATISTICHE E RICERCHE (NUOVA SEZIONE)
# ==========================================
elif menu == "🔍 Statistiche Giocatore":
    st.title("Database Giocatori e Ricerca Avanzata")
    
    if not db["tornei"]:
        st.warning("Nessun dato disponibile. Gioca qualche torneo prima!")
    else:
        # Strutture per estrazione dati
        tutti_giocatori = set()
        giocatore_circuito = {}
        tornei_info = {} 
        tutti_anni = set()
        
        for t_data in db["tornei"].values():
            t_base = t_data.get("nome_base", "")
            t_circ = t_data.get("circuito", "")
            t_cat = t_data.get("categoria", "")
            t_anno = t_data.get("anno", 2026)
            
            tutti_anni.add(t_anno)
            
            nome_torneo_formattato = f"{t_base} ({t_cat})"
            if nome_torneo_formattato not in tornei_info:
                tornei_info[nome_torneo_formattato] = {"circuito": t_circ}
                
            for matches in t_data["tabellone"].values():
                for m in matches:
                    p1_nome = nome_puro(m["p1"]) if m["p1"] not in ["TBD", "Bye"] else ""
                    p2_nome = nome_puro(m["p2"]) if m["p2"] not in ["TBD", "Bye"] else ""
                    
                    if p1_nome:
                        tutti_giocatori.add(p1_nome)
                        giocatore_circuito[p1_nome] = t_circ
                    if p2_nome:
                        tutti_giocatori.add(p2_nome)
                        giocatore_circuito[p2_nome] = t_circ
                        
        tutti_giocatori = sorted(list(tutti_giocatori))
        tutti_anni = sorted(list(tutti_anni), reverse=True)
        
        st.markdown("### 🛠️ Imposta i Filtri")
        
        c1, c2, c3, c4, c5 = st.columns(5)
        
        giocatore_cercato = c1.selectbox("👤 Giocatore Target", ["Tutti"] + tutti_giocatori)
        
        tornei_disponibili = []
        circuito_target = giocatore_circuito.get(giocatore_cercato, "")
        
        for nome_formattato, info in tornei_info.items():
            if giocatore_cercato != "Tutti":
                if info["circuito"] == circuito_target:
                    tornei_disponibili.append(nome_formattato)
            else:
                tornei_disponibili.append(nome_formattato)
                
        tornei_disponibili = sorted(list(set(tornei_disponibili)))
        
        filtro_anno = c2.multiselect("📅 Anno", tutti_anni)
        filtro_cat = c3.multiselect("🏷️ Categoria", ["Slam", "Finals", "1000", "500", "250", "Challenger"])
        filtro_sup = c4.multiselect("🌱 Superficie", ["Cemento", "Terra Rossa", "Erba", "Sintetico"])
        filtro_torneo = c5.multiselect("🏆 Torneo", tornei_disponibili)
        
        st.markdown("### 🎯 Filtri Esito (Solo se selezioni un giocatore)")
        
        # --- LOGICA DINAMICA PER GLI ESITI ---
        esiti_possibili = ["Qualsiasi", "Solo Vittorie", "Solo Sconfitte"]
        
        if giocatore_cercato != "Tutti":
            # I 3 set sono sempre possibili (Sia ATP che WTA, sia Slam che 250)
            esiti_possibili.extend(["Vittoria 2-0", "Vittoria 2-1", "Sconfitta 0-2", "Sconfitta 1-2"])
            
            # I 5 set vengono aggiunti SOLO per gli uomini (ATP) e SOLO se gli Slam non sono stati esclusi
            if circuito_target == "ATP":
                if not filtro_cat or "Slam" in filtro_cat:
                    esiti_possibili.extend([
                        "Vittoria 3-0", "Vittoria 3-1", "Vittoria 3-2", 
                        "Sconfitta 0-3", "Sconfitta 1-3", "Sconfitta 2-3"
                    ])
                    
        filtro_esito = st.selectbox("Esito Partita", esiti_possibili, disabled=(giocatore_cercato=="Tutti"))
        
        if st.button("🔍 Applica Filtri e Ricerca"):
            risultati = []
            
            partite_giocate, vittorie, sconfitte = 0, 0, 0
            set_vinti_tot, set_persi_tot = 0, 0
            tornei_giocati = set()
            tornei_vinti = set()
            dettaglio_set_vinti = {"6-0":0, "6-1":0, "6-2":0, "6-3":0, "6-4":0, "7-5":0, "7-6":0, "Altro":0}
            dettaglio_set_persi = {"0-6":0, "1-6":0, "2-6":0, "3-6":0, "4-6":0, "5-7":0, "6-7":0, "Altro":0}
            
            for t_id, t_data in db["tornei"].items():
                nome_torneo_formattato = f"{t_data.get('nome_base', '')} ({t_data.get('categoria', '')})"
                
                # Applicazione dei filtri globali
                if filtro_anno and t_data.get("anno") not in filtro_anno: continue
                if filtro_cat and t_data.get("categoria") not in filtro_cat: continue
                if filtro_torneo and nome_torneo_formattato not in filtro_torneo: continue
                if filtro_sup and t_data.get("superficie") not in filtro_sup: continue
                
                for turno, matches in t_data["tabellone"].items():
                    for m in matches:
                        p1_puro = nome_puro(m["p1"]) if m["p1"] not in ["TBD", "Bye"] else ""
                        p2_puro = nome_puro(m["p2"]) if m["p2"] not in ["TBD", "Bye"] else ""
                        winner_puro = nome_puro(m["winner"]) if m["winner"] else ""
                        
                        if giocatore_cercato != "Tutti":
                            if p1_puro == giocatore_cercato or p2_puro == giocatore_cercato:
                                tornei_giocati.add(t_id)
                                if t_data.get("vincitore_assoluto") and nome_puro(t_data["vincitore_assoluto"]) == giocatore_cercato:
                                    tornei_vinti.add(t_id)

                        if not m["score"] or m["score"] == "Walkover": continue
                        
                        coinvolto, ha_vinto, is_p1 = False, False, False
                        
                        if giocatore_cercato == "Tutti":
                            coinvolto = True
                        elif giocatore_cercato == p1_puro:
                            coinvolto, ha_vinto, is_p1 = True, (winner_puro == p1_puro), True
                        elif giocatore_cercato == p2_puro:
                            coinvolto, ha_vinto, is_p1 = True, (winner_puro == p2_puro), False
                            
                        if coinvolto:
                            sets_won, sets_lost = 0, 0
                            score_str_clean = m["score"].replace("Rit.", "").strip()
                            set_scores = score_str_clean.split()
                            
                            for s in set_scores:
                                s_clean = s.split('(')[0] if '(' in s else s 
                                try:
                                    g1, g2 = map(int, s_clean.split('-'))
                                    p_games = g1 if is_p1 else g2
                                    opp_games = g2 if is_p1 else g1
                                    
                                    if p_games > opp_games:
                                        sets_won += 1
                                        if giocatore_cercato != "Tutti":
                                            set_vinti_tot += 1
                                            key = f"{p_games}-{opp_games}"
                                            if key in dettaglio_set_vinti: dettaglio_set_vinti[key] += 1
                                            else: dettaglio_set_vinti["Altro"] += 1
                                            
                                    elif opp_games > p_games:
                                        sets_lost += 1
                                        if giocatore_cercato != "Tutti":
                                            set_persi_tot += 1
                                            key_perso = f"{p_games}-{opp_games}" 
                                            if key_perso in dettaglio_set_persi: dettaglio_set_persi[key_perso] += 1
                                            else: dettaglio_set_persi["Altro"] += 1
                                except:
                                    pass
                            
                            passa_filtro = True
                            if giocatore_cercato != "Tutti" and filtro_esito != "Qualsiasi":
                                if filtro_esito == "Solo Vittorie" and not ha_vinto: passa_filtro = False
                                elif filtro_esito == "Solo Sconfitte" and ha_vinto: passa_filtro = False
                                elif filtro_esito == "Vittoria 2-0" and not (ha_vinto and sets_won==2 and sets_lost==0): passa_filtro = False
                                elif filtro_esito == "Vittoria 2-1" and not (ha_vinto and sets_won==2 and sets_lost==1): passa_filtro = False
                                elif filtro_esito == "Vittoria 3-0" and not (ha_vinto and sets_won==3 and sets_lost==0): passa_filtro = False
                                elif filtro_esito == "Vittoria 3-1" and not (ha_vinto and sets_won==3 and sets_lost==1): passa_filtro = False
                                elif filtro_esito == "Vittoria 3-2" and not (ha_vinto and sets_won==3 and sets_lost==2): passa_filtro = False
                                elif filtro_esito == "Sconfitta 0-2" and not (not ha_vinto and sets_won==0 and sets_lost==2): passa_filtro = False
                                elif filtro_esito == "Sconfitta 1-2" and not (not ha_vinto and sets_won==1 and sets_lost==2): passa_filtro = False
                                elif filtro_esito == "Sconfitta 0-3" and not (not ha_vinto and sets_won==0 and sets_lost==3): passa_filtro = False
                                elif filtro_esito == "Sconfitta 1-3" and not (not ha_vinto and sets_won==1 and sets_lost==3): passa_filtro = False
                                elif filtro_esito == "Sconfitta 2-3" and not (not ha_vinto and sets_won==2 and sets_lost==3): passa_filtro = False
                            
                            if passa_filtro:
                                if giocatore_cercato != "Tutti":
                                    partite_giocate += 1
                                    if ha_vinto: vittorie += 1
                                    else: sconfitte += 1
                                    
                                esito_icon = "🎾"
                                if giocatore_cercato != "Tutti":
                                    esito_icon = "✅" if winner_puro == giocatore_cercato else "❌"
                                    
                                risultati.append({
                                    "Torneo_Anno": f"{t_data.get('nome_base', '')} {t_data.get('anno', '')}",
                                    "Categoria": t_data.get("categoria", ""), 
                                    "Superficie": t_data.get("superficie", ""),
                                    "Turno": nome_turno(len(matches)),
                                    "Match": f"{m['p1']} vs {m['p2']}",
                                    "Punteggio": m['score'],
                                    "Icona": esito_icon
                                })
            
            mostra_stats_globali = (giocatore_cercato != "Tutti") and (len(filtro_torneo) == 0)
            
            # ----------------------------------------
            # RENDERIZZAZIONE DASHBOARD STATISTICHE
            # ----------------------------------------
            if mostra_stats_globali:
                st.markdown(f"## 📊 Statistiche Analitiche per {giocatore_cercato}")
                
                st.markdown("#### 🏆 Tornei")
                c_t1, c_t2, c_t3 = st.columns(3)
                c_t1.metric("Tornei Giocati", len(tornei_giocati))
                c_t2.metric("Tornei Vinti", len(tornei_vinti))
                win_rate_tornei = (len(tornei_vinti) / len(tornei_giocati) * 100) if len(tornei_giocati) > 0 else 0
                c_t3.metric("Win Rate Tornei", f"{win_rate_tornei:.1f}%")
                
                # --- Elenco Tornei Vinti e Giocati ---
                if tornei_vinti:
                    st.success(f"🏆 **Tornei Vinti:** {', '.join(sorted(list(tornei_vinti)))}")
                if tornei_giocati:
                    with st.expander("Vedi l'elenco completo dei tornei giocati"):
                        st.write(", ".join(sorted(list(tornei_giocati))))
                
                st.markdown("#### 🎾 Partite e Set")
                win_rate = (vittorie / partite_giocate * 100) if partite_giocate > 0 else 0
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Partite Giocate", partite_giocate)
                c2.metric("Vittorie", vittorie)
                c3.metric("Sconfitte", sconfitte)
                c4.metric("Win Rate Match", f"{win_rate:.1f}%")
                
                set_tot = set_vinti_tot + set_persi_tot
                set_win_rate = (set_vinti_tot / set_tot * 100) if set_tot > 0 else 0
                c5, c6, c7 = st.columns(3)
                c5.metric("Set Vinti", set_vinti_tot)
                c6.metric("Set Persi", set_persi_tot)
                c7.metric("Win Rate Set", f"{set_win_rate:.1f}%")
                
                st.markdown("#### 🎯 Dettaglio Punteggi Set")
                col_vinti, col_persi = st.columns(2)
                with col_vinti:
                    st.success("**Esito Set a Favore**")
                    for k, v in dettaglio_set_vinti.items():
                        if v > 0: st.write(f"✅ **{k}**: {v} volte")
                with col_persi:
                    st.error("**Esito Set a Sfavore**")
                    for k, v in dettaglio_set_persi.items():
                        if v > 0: st.write(f"❌ **{k}**: {v} volte")
                
                st.markdown("---")
            
            # ----------------------------------------
            # RENDERIZZAZIONE LISTA PARTITE RAGGRUPPATA
            # ----------------------------------------
            if risultati:
                partite_raggruppate = {}
                for r in risultati:
                    chiave_torneo = f"{r['Torneo_Anno']} - {r['Categoria']} ({r['Superficie']})"
                    if chiave_torneo not in partite_raggruppate:
                        partite_raggruppate[chiave_torneo] = []
                    partite_raggruppate[chiave_torneo].append(r)
                
                for nome_torneo, lista_partite in partite_raggruppate.items():
                    st.markdown(f"#### 🏆 {nome_torneo}")
                    for p in lista_partite:
                        st.write(f"↳ {p['Icona']} **{p['Turno']}**: {p['Match']} **[{p['Punteggio']}]**")
                    st.write("") 
            else:
                st.warning("Nessuna partita trovata con questi filtri.")

# ==========================================
# 5. HEAD TO HEAD
# ==========================================
elif menu == "🤝 Head to Head":
    st.title("Scontri Diretti (Head to Head)")
    
    if not db["tornei"]:
        st.warning("Nessun dato disponibile. Gioca qualche torneo prima!")
    else:
        # Estrazione di tutti i giocatori unici per popolare i menu a tendina
        tutti_giocatori = set()
        for t_data in db["tornei"].values():
            for matches in t_data["tabellone"].values():
                for m in matches:
                    if m["p1"] not in ["TBD", "Bye"]: tutti_giocatori.add(nome_puro(m["p1"]))
                    if m["p2"] not in ["TBD", "Bye"]: tutti_giocatori.add(nome_puro(m["p2"]))
        
        tutti_giocatori = sorted(list(tutti_giocatori))
        
        if len(tutti_giocatori) < 2:
            st.info("Non ci sono ancora abbastanza giocatori nel database per fare un confronto.")
        else:
            st.markdown("### ⚔️ Seleziona i Giocatori")
            col1, col2 = st.columns(2)
            
            # Impostiamo index=None e aggiungiamo il placeholder
            giocatore1 = col1.selectbox("Giocatore 1", tutti_giocatori, index=None, placeholder="Scegli un giocatore...")
            
            # Esclude il Giocatore 1 dalla lista del Giocatore 2 (se è stato già selezionato)
            opzioni_g2 = [g for g in tutti_giocatori if g != giocatore1]
            giocatore2 = col2.selectbox("Giocatore 2", opzioni_g2, index=None, placeholder="Scegli un giocatore...")
            
            if st.button("🔄 Genera H2H"):
                # Controllo di sicurezza: verifica che entrambi i campi siano stati compilati
                if not giocatore1 or not giocatore2:
                    st.error("Seleziona entrambi i giocatori prima di generare l'Head to Head!")
                else:
                    match_trovati = []
                    vittorie_g1 = 0
                    vittorie_g2 = 0
                    
                    # Ricerca di tutti i match tra i due
                    for t_id, t_data in db["tornei"].items():
                        for turno, matches in t_data["tabellone"].items():
                            for m in matches:
                                # Ignora i match vuoti o i walkover
                                if not m["score"] or m["score"] == "Walkover": continue
                                
                                p1_puro = nome_puro(m["p1"])
                                p2_puro = nome_puro(m["p2"])
                                
                                # Verifica se sono esattamente loro due ad affrontarsi
                                is_h2h = (p1_puro == giocatore1 and p2_puro == giocatore2) or (p1_puro == giocatore2 and p2_puro == giocatore1)
                                
                                if is_h2h:
                                    winner_puro = nome_puro(m["winner"]) if m["winner"] else ""
                                    
                                    if winner_puro == giocatore1: 
                                        vittorie_g1 += 1
                                    elif winner_puro == giocatore2: 
                                        vittorie_g2 += 1
                                    
                                    match_trovati.append({
                                        "Anno": t_data.get("anno", 0),
                                        "Torneo": f"{t_data.get('nome_base', '')} {t_data.get('anno', '')} - {t_data.get('categoria', '')} ({t_data.get('superficie', '')})",
                                        "Turno": nome_turno(len(matches)),
                                        "Match": f"{m['p1']} vs {m['p2']}",
                                        "Punteggio": m['score'],
                                        "Vincitore": winner_puro
                                    })
                    
                    st.markdown("---")
                    
                    # Ordinamento cronologico (i match più recenti in alto)
                    match_trovati = sorted(match_trovati, key=lambda x: x["Anno"], reverse=True)
                    
                    # GRAFICA RISULTATO H2H
                    st.markdown(
                        f"<h1 style='text-align: center; color: #1f77b4; font-size: 3em; margin-bottom: 0;'>"
                        f"{giocatore1} &nbsp;&nbsp; {vittorie_g1} - {vittorie_g2} &nbsp;&nbsp; {giocatore2}"
                        f"</h1>", 
                        unsafe_allow_html=True
                    )
                    st.markdown("---")
                    
                    if match_trovati:
                        st.success(f"Trovati {len(match_trovati)} scontri diretti registrati.")
                        
                        for r in match_trovati:
                            # Mostra un'icona verde per indicare chi ha vinto tra i due
                            if r["Vincitore"] == giocatore1:
                                esito = f"✅ Vince **{giocatore1}**"
                            else:
                                esito = f"✅ Vince **{giocatore2}**"
                                
                            st.markdown(f"#### 🏆 {r['Torneo']}")
                            st.write(f"↳ {esito} in {r['Turno']}: {r['Match']} **[{r['Punteggio']}]**")
                            st.write("")
                    else:
                        st.info(f"Nessun match ufficiale registrato tra {giocatore1} e {giocatore2}.")

# ==========================================
# 6. RACE (CLASSIFICA DELL'ANNO)
# ==========================================
elif menu == "📈 Race":
    st.title("Classifica Race")
    st.markdown("Questa classifica mostra i punti guadagnati nell'anno solare selezionato.")
    
    if not db["tornei"]:
        st.warning("Nessun torneo disponibile. Inserisci dei tornei per generare la classifica.")
    else:
        anni_disponibili = sorted(list(set([t.get("anno", 2026) for t in db["tornei"].values()])), reverse=True)
        
        c1, c2 = st.columns(2)
        anno_sel = c1.selectbox("📅 Seleziona Anno", anni_disponibili)
        circuito_sel = c2.selectbox("🎾 Seleziona Circuito", ["ATP", "WTA"])
        
        # Filtra i tornei
        tornei_validi = {k: v for k, v in db["tornei"].items() if v.get("anno", 2026) == anno_sel and v.get("circuito", "") == circuito_sel}
        
        if not tornei_validi:
            st.info("Nessun torneo giocato in questo anno/circuito.")
        else:
            classifica = {}
            
            for t_id, t_data in tornei_validi.items():
                cat = t_data.get("categoria", "250")
                part = t_data.get("partecipanti", 32)
                
                # Tracciamo il "massimo livello" raggiunto da ogni giocatore in questo torneo
                livello_giocatori = {}
                
                if t_data.get("vincitore_assoluto"):
                    vincitore_puro = nome_puro(t_data["vincitore_assoluto"])
                    livello_giocatori[vincitore_puro] = "Vincitore"
                
                # Scorriamo i turni per assegnare il livello raggiunto (si sovrascrive man mano che avanzano)
                for t in range(1, t_data["num_turni"] + 1):
                    turno_key = f"T{t}"
                    nome_t = nome_turno(len(t_data["tabellone"][turno_key]))
                    
                    for m in t_data["tabellone"][turno_key]:
                        p1_nome = nome_puro(m["p1"]) if m["p1"] not in ["TBD", "Bye"] else ""
                        p2_nome = nome_puro(m["p2"]) if m["p2"] not in ["TBD", "Bye"] else ""
                        
                        if p1_nome and p1_nome not in livello_giocatori: livello_giocatori[p1_nome] = nome_t
                        if p2_nome and p2_nome not in livello_giocatori: livello_giocatori[p2_nome] = nome_t
                        
                        # Aggiorniamo chi ha vinto per portarlo al turno successivo
                        if m["winner"] and m["winner"] not in ["TBD", "Bye"]:
                            winner_puro = nome_puro(m["winner"])
                            if winner_puro not in livello_giocatori or livello_giocatori[winner_puro] != "Vincitore":
                                # Se non è il vincitore assoluto del torneo, assegniamo temporaneamente il turno in cui ha appena vinto 
                                # (verrà sovrascritto al giro dopo, ma garantisce che i giocatori attivi nel torneo ricevano i punti live)
                                turno_succ = nome_turno(len(t_data["tabellone"][turno_key]) // 2)
                                livello_giocatori[winner_puro] = turno_succ

                # Calcolo effettivo dei punti
                for giocatore, livello in livello_giocatori.items():
                    punti = calcola_punti(circuito_sel, cat, part, livello)
                    
                    if giocatore not in classifica:
                        classifica[giocatore] = {"Punti": 0, "Tornei Giocati": 0}
                    
                    classifica[giocatore]["Punti"] += punti
                    classifica[giocatore]["Tornei Giocati"] += 1
            
            # Formattazione per la tabella
            dati_tabella = []
            for giocatore, stats in classifica.items():
                if stats["Punti"] > 0: # Mostra solo chi ha almeno 1 punto
                    dati_tabella.append({
                        "Giocatore": giocatore,
                        "Punti ATP" if circuito_sel == "ATP" else "Punti WTA": stats["Punti"],
                        "Tornei Giocati": stats["Tornei Giocati"]
                    })
            
            # Ordinamento decrescente
            col_punti = "Punti ATP" if circuito_sel == "ATP" else "Punti WTA"
            dati_tabella = sorted(dati_tabella, key=lambda x: x[col_punti], reverse=True)
            
            # Aggiunta della colonna Posizione (Rank)
            for i, row in enumerate(dati_tabella):
                row["Rank"] = i + 1
            
            # Riorganizziamo l'ordine delle colonne (Rank per primo)
            dati_ordinati = [{"Rank": r["Rank"], "Giocatore": r["Giocatore"], col_punti: r[col_punti], "Tornei": r["Tornei Giocati"]} for r in dati_tabella]
            
            st.markdown("---")
            st.markdown(f"### 🌐 Race {anno_sel} ({circuito_sel})")
            
            # Visualizziamo la tabella
            import pandas as pd
            df = pd.DataFrame(dati_ordinati)
            
            # Togliamo l'indice automatico di Pandas e mostriamo
            st.dataframe(df, hide_index=True, use_container_width=True)

# ==========================================
# 7. RANKING MONDIALE (52 SETTIMANE)
# ==========================================
elif menu == "🌍 Ranking Mondiale":
    st.title("Ranking Mondiale")
    
    if not db["tornei"]:
        st.warning("Nessun torneo disponibile. Inserisci dei tornei per generare la classifica.")
    else:
        # Trova automaticamente l'anno "corrente" (il più alto presente a database)
        anni_disponibili = sorted(list(set([t.get("anno", 2026) for t in db["tornei"].values()])))
        anno_corrente = max(anni_disponibili)
        
        circuito_sel = st.selectbox("🎾 Seleziona Circuito", ["ATP", "WTA"])
        
        # 1. Raggruppiamo i tornei per "nome_base" (es. tutti i "Wimbledon" insieme)
        tornei_base = {}
        for t_id, t_data in db["tornei"].items():
            if t_data.get("circuito", "") == circuito_sel:
                n_base = t_data.get("nome_base", "")
                if n_base not in tornei_base:
                    tornei_base[n_base] = {}
                tornei_base[n_base][t_data.get("anno")] = (t_id, t_data)
        
        classifica_ranking = {}
        
        # 2. Il sistema decide automaticamente quale edizione fa testo
        for n_base, edizioni in tornei_base.items():
            edizione_da_conteggiare = None
            
            # Se l'edizione dell'anno corrente c'è, scarta la vecchia.
            if anno_corrente in edizioni:
                edizione_da_conteggiare = edizioni[anno_corrente]
            # Altrimenti tieni i punti dell'anno precedente
            elif (anno_corrente - 1) in edizioni:
                edizione_da_conteggiare = edizioni[anno_corrente - 1]
                
            if edizione_da_conteggiare:
                t_id, t_data = edizione_da_conteggiare
                cat = t_data.get("categoria", "250")
                part = t_data.get("partecipanti", 32)
                
                livello_giocatori = {}
                
                if t_data.get("vincitore_assoluto"):
                    vincitore_puro = nome_puro(t_data["vincitore_assoluto"])
                    livello_giocatori[vincitore_puro] = "Vincitore"
                
                for t in range(1, t_data["num_turni"] + 1):
                    turno_key = f"T{t}"
                    nome_t = nome_turno(len(t_data["tabellone"][turno_key]))
                    
                    for m in t_data["tabellone"][turno_key]:
                        p1_nome = nome_puro(m["p1"]) if m["p1"] not in ["TBD", "Bye"] else ""
                        p2_nome = nome_puro(m["p2"]) if m["p2"] not in ["TBD", "Bye"] else ""
                        
                        if p1_nome and p1_nome not in livello_giocatori: livello_giocatori[p1_nome] = nome_t
                        if p2_nome and p2_nome not in livello_giocatori: livello_giocatori[p2_nome] = nome_t
                        
                        if m["winner"] and m["winner"] not in ["TBD", "Bye"]:
                            winner_puro = nome_puro(m["winner"])
                            if winner_puro not in livello_giocatori or livello_giocatori[winner_puro] != "Vincitore":
                                turno_succ = nome_turno(len(t_data["tabellone"][turno_key]) // 2)
                                livello_giocatori[winner_puro] = turno_succ

                # Assegnazione Punti
                for giocatore, livello in livello_giocatori.items():
                    punti = calcola_punti(circuito_sel, cat, part, livello)
                    
                    if giocatore not in classifica_ranking:
                        classifica_ranking[giocatore] = {"Punti": 0, "Tornei_Conteggiati": 0}
                    
                    if punti > 0:
                        classifica_ranking[giocatore]["Punti"] += punti
                        classifica_ranking[giocatore]["Tornei_Conteggiati"] += 1
        
        # 3. Creazione Tabella e Ordinamento
        dati_tabella = []
        for giocatore, stats in classifica_ranking.items():
            if stats["Punti"] > 0:
                dati_tabella.append({
                    "Giocatore": giocatore,
                    "Punti": stats["Punti"],
                    "Tornei Validi": stats["Tornei_Conteggiati"]
                })
        
        # Ordina per Punti decrescenti
        dati_tabella = sorted(dati_tabella, key=lambda x: x["Punti"], reverse=True)
        
        # Assegna il Rank
        for i, row in enumerate(dati_tabella):
            row["Rank"] = i + 1
            
        dati_ordinati = [{"Rank": r["Rank"], "Giocatore": r["Giocatore"], "Punti": r["Punti"], "Tornei Validi": r["Tornei Validi"]} for r in dati_tabella]
        
        st.markdown("---")
        st.markdown(f"### 🌍 Ranking Mondiale LIVE ({circuito_sel})")
        
        import pandas as pd
        df = pd.DataFrame(dati_ordinati)
        st.dataframe(df, hide_index=True, use_container_width=True)