"""
Atlas Matching System — Interfaccia Web Streamlit
Impact SB | Co-Housing Intergenerazionale
"""

import streamlit as st
import sqlite3
import os
from datetime import datetime

# ─── Configurazione pagina ────────────────────────────────────────────────────
st.set_page_config(
    page_title="Atlas Matching — Impact SB",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = "atlas_matching.db"

# ─── CSS personalizzato ───────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1a472a, #2d6a4f);
        padding: 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 2rem;
    }
    .kpi-card {
        background: #f8f9fa;
        border-left: 4px solid #2d6a4f;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    .match-card {
        background: white;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1.2rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .score-badge {
        background: #2d6a4f;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-weight: bold;
        font-size: 1.1rem;
    }
    .sdg-badge {
        background: #e8f5e9;
        color: #1a472a;
        padding: 0.2rem 0.6rem;
        border-radius: 12px;
        font-size: 0.85rem;
        margin: 0.2rem;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)


# ─── Database ─────────────────────────────────────────────────────────────────
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS anziani (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL, eta INTEGER, citta TEXT NOT NULL,
            quartiere TEXT, stanze_disponibili INTEGER DEFAULT 1,
            esigenze TEXT, preferenze_genere TEXT, contatto TEXT, note TEXT,
            creato_il TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS giovani (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL, eta INTEGER, citta TEXT NOT NULL,
            quartiere TEXT, budget_max REAL, competenze TEXT,
            disponibilita_ore TEXT, genere TEXT, tipo TEXT, contatto TEXT, note TEXT,
            creato_il TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS match (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            anziano_id INTEGER, giovane_id INTEGER, score REAL,
            stato TEXT DEFAULT 'proposto',
            data_match TIMESTAMP DEFAULT CURRENT_TIMESTAMP, note TEXT
        );
    """)
    conn.commit()
    conn.close()


init_db()


# ─── Matching Engine ──────────────────────────────────────────────────────────
def calcola_score(anziano, giovane):
    score = 0.0
    if anziano["citta"].lower().strip() != giovane["citta"].lower().strip():
        return 0.0
    score += 40

    if anziano.get("quartiere") and giovane.get("quartiere"):
        if anziano["quartiere"].lower().strip() == giovane["quartiere"].lower().strip():
            score += 10

    esigenze = set(e.strip().lower() for e in (anziano.get("esigenze") or "").split(",") if e.strip())
    competenze = set(c.strip().lower() for c in (giovane.get("competenze") or "").split(",") if c.strip())
    if esigenze:
        score += 30 * (len(esigenze & competenze) / len(esigenze))

    pref = (anziano.get("preferenze_genere") or "Indifferente").lower()
    genere = (giovane.get("genere") or "").lower()
    if pref == "indifferente" or pref == genere:
        score += 10

    disp = (giovane.get("disponibilita_ore") or "").lower()
    score += 10 if "flessibile" in disp else (5 if disp else 0)

    return round(score, 1)


# ─── Sidebar navigazione ──────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://via.placeholder.com/200x60/1a472a/ffffff?text=Impact+SB", use_container_width=True)
    st.markdown("### 🤝 Atlas Matching")
    st.markdown("*Co-Housing Intergenerazionale*")
    st.divider()
    pagina = st.radio("Navigazione", [
        "🏠 Dashboard",
        "👴 Registra Anziano",
        "🎓 Registra Giovane",
        "🔍 Matching",
        "📊 Report ESG"
    ])


# ─── DASHBOARD ────────────────────────────────────────────────────────────────
if pagina == "🏠 Dashboard":
    st.markdown("""
    <div class="main-header">
        <h1>🤝 Atlas Matching System</h1>
        <p>Piattaforma di Co-Housing Intergenerazionale — Impact SB</p>
    </div>
    """, unsafe_allow_html=True)

    conn = get_conn()
    n_anziani = conn.execute("SELECT COUNT(*) FROM anziani").fetchone()[0]
    n_giovani = conn.execute("SELECT COUNT(*) FROM giovani").fetchone()[0]
    n_match = conn.execute("SELECT COUNT(*) FROM match").fetchone()[0]
    score_medio = conn.execute("SELECT AVG(score) FROM match").fetchone()[0] or 0
    conn.close()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("👴 Anziani registrati", n_anziani)
    col2.metric("🎓 Giovani registrati", n_giovani)
    col3.metric("🔗 Match generati", n_match)
    col4.metric("⭐ Score medio", f"{score_medio:.1f}/100")

    st.divider()
    st.markdown("### Come funziona Atlas")
    c1, c2, c3, c4 = st.columns(4)
    c1.info("**1. Registra** il profilo anziano o giovane")
    c2.info("**2. Atlas analizza** compatibilità e genera match")
    c3.info("**3. Valuta** i match proposti")
    c4.info("**4. Genera** report ESG per i bandi")


# ─── REGISTRA ANZIANO ─────────────────────────────────────────────────────────
elif pagina == "👴 Registra Anziano":
    st.title("👴 Registrazione Anziano")
    st.markdown("Compila il profilo per trovare il giovane più compatibile.")

    with st.form("form_anziano"):
        col1, col2 = st.columns(2)
        with col1:
            nome = st.text_input("Nome e Cognome *")
            eta = st.number_input("Età *", min_value=60, max_value=100, value=70)
            citta = st.text_input("Città *")
            quartiere = st.text_input("Quartiere (opzionale)")
        with col2:
            stanze = st.number_input("Stanze disponibili", min_value=1, max_value=5, value=1)
            preferenze_genere = st.selectbox("Preferenza genere coinquilino", ["Indifferente", "Maschile", "Femminile"])
            contatto = st.text_input("Contatto (email o telefono) *")

        esigenze = st.multiselect("Di cosa hai bisogno?", [
            "compagnia", "spesa", "accompagnamento", "cucina",
            "pulizie", "assistenza informatica", "guida", "giardinaggio"
        ])
        note = st.text_area("Note aggiuntive (opzionale)")

        submitted = st.form_submit_button("✅ Registra profilo", type="primary")

        if submitted:
            if nome and citta and contatto:
                conn = get_conn()
                conn.execute("""
                    INSERT INTO anziani (nome, eta, citta, quartiere, stanze_disponibili,
                                        esigenze, preferenze_genere, contatto, note)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (nome, eta, citta, quartiere, stanze,
                      ", ".join(esigenze), preferenze_genere, contatto, note))
                conn.commit()
                conn.close()
                st.success(f"✅ Profilo di **{nome}** registrato con successo!")
                st.balloons()
            else:
                st.error("Compila i campi obbligatori: Nome, Città, Contatto.")


# ─── REGISTRA GIOVANE ─────────────────────────────────────────────────────────
elif pagina == "🎓 Registra Giovane":
    st.title("🎓 Registrazione Giovane")
    st.markdown("Compila il profilo per trovare la soluzione abitativa più adatta.")

    with st.form("form_giovane"):
        col1, col2 = st.columns(2)
        with col1:
            nome = st.text_input("Nome e Cognome *")
            eta = st.number_input("Età *", min_value=18, max_value=40, value=23)
            citta = st.text_input("Città *")
            quartiere = st.text_input("Quartiere preferito (opzionale)")
        with col2:
            budget = st.number_input("Budget massimo mensile (€)", min_value=0, max_value=2000, value=400)
            tipo = st.selectbox("Situazione attuale", ["Studente", "Lavoratore", "Ricercatore ESG", "Altro"])
            genere = st.selectbox("Genere", ["Maschile", "Femminile", "Altro"])
            contatto = st.text_input("Contatto (email o telefono) *")

        competenze = st.multiselect("Cosa puoi offrire?", [
            "compagnia", "spesa", "accompagnamento", "cucina",
            "pulizie", "assistenza informatica", "guida", "giardinaggio"
        ])
        disponibilita = st.selectbox("Disponibilità oraria", ["Flessibile", "Mattina", "Pomeriggio", "Sera", "Weekend"])
        note = st.text_area("Note aggiuntive (opzionale)")

        submitted = st.form_submit_button("✅ Registra profilo", type="primary")

        if submitted:
            if nome and citta and contatto:
                conn = get_conn()
                conn.execute("""
                    INSERT INTO giovani (nome, eta, citta, quartiere, budget_max,
                                        competenze, disponibilita_ore, genere, tipo, contatto, note)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (nome, eta, citta, quartiere, budget,
                      ", ".join(competenze), disponibilita, genere, tipo, contatto, note))
                conn.commit()
                conn.close()
                st.success(f"✅ Profilo di **{nome}** registrato con successo!")
                st.balloons()
            else:
                st.error("Compila i campi obbligatori: Nome, Città, Contatto.")


# ─── MATCHING ─────────────────────────────────────────────────────────────────
elif pagina == "🔍 Matching":
    st.title("🔍 Motore di Matching")

    soglia = st.slider("Soglia minima di compatibilità", 0, 100, 50)

    if st.button("🚀 Avvia Matching Globale", type="primary"):
        conn = get_conn()
        anziani = [dict(r) for r in conn.execute("SELECT * FROM anziani").fetchall()]
        giovani = [dict(r) for r in conn.execute("SELECT * FROM giovani").fetchall()]
        conn.close()

        risultati = []
        for a in anziani:
            for g in giovani:
                score = calcola_score(a, g)
                if score >= soglia:
                    risultati.append({"anziano": a, "giovane": g, "score": score})

        risultati.sort(key=lambda x: x["score"], reverse=True)

        if risultati:
            st.success(f"✅ Trovati **{len(risultati)} match** con score ≥ {soglia}")
            for r in risultati:
                a, g, score = r["anziano"], r["giovane"], r["score"]
                with st.container():
                    st.markdown(f"""
                    <div class="match-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <div>
                                <strong>👴 {a['nome']}</strong> ({a['eta']} anni, {a['citta']})
                                &nbsp;↔&nbsp;
                                <strong>🎓 {g['nome']}</strong> ({g['eta']} anni, {g['citta']})
                            </div>
                            <span class="score-badge">{score}/100</span>
                        </div>
                        <hr style="margin:0.5rem 0">
                        <small>
                            Esigenze: <em>{a.get('esigenze','—')}</em> &nbsp;|&nbsp;
                            Competenze: <em>{g.get('competenze','—')}</em>
                        </small>
                    </div>
                    """, unsafe_allow_html=True)

                    # Salva match
                    conn = get_conn()
                    existing = conn.execute(
                        "SELECT id FROM match WHERE anziano_id=? AND giovane_id=?",
                        (a["id"], g["id"])
                    ).fetchone()
                    if not existing:
                        conn.execute(
                            "INSERT INTO match (anziano_id, giovane_id, score) VALUES (?,?,?)",
                            (a["id"], g["id"], score)
                        )
                        conn.commit()
                    conn.close()
        else:
            st.warning(f"Nessun match trovato con soglia {soglia}. Prova ad abbassarla.")


# ─── REPORT ESG ───────────────────────────────────────────────────────────────
elif pagina == "📊 Report ESG":
    st.title("📊 Report di Impatto ESG")

    conn = get_conn()
    n_anziani = conn.execute("SELECT COUNT(*) FROM anziani").fetchone()[0]
    n_giovani = conn.execute("SELECT COUNT(*) FROM giovani").fetchone()[0]
    n_match = conn.execute("SELECT COUNT(*) FROM match").fetchone()[0]
    score_medio = conn.execute("SELECT AVG(score) FROM match").fetchone()[0] or 0
    tipi = dict(conn.execute("SELECT tipo, COUNT(*) FROM giovani GROUP BY tipo").fetchall())
    conn.close()

    persone = n_anziani + n_giovani
    ore_anno = n_match * 20 * 12
    valore_sociale = ore_anno * 15
    co2 = n_match * 50

    mese = datetime.now().month
    trimestre = (mese - 1) // 3 + 1
    periodo = f"{datetime.now().year}-Q{trimestre}"

    st.markdown(f"**Periodo:** {periodo} &nbsp;|&nbsp; **Generato il:** {datetime.now().strftime('%d/%m/%Y')}")
    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📌 Attività Piattaforma")
        st.metric("Persone coinvolte", persone)
        st.metric("Match generati", n_match)
        st.metric("Score medio compatibilità", f"{score_medio:.1f}/100")

        st.markdown("#### 🌱 KPI Ambientali")
        st.metric("CO₂ risparmiata/anno (stima)", f"{co2} kg")

    with col2:
        st.markdown("#### 💚 KPI Impatto Sociale")
        st.metric("Ore assistenza stimate/anno", f"{ore_anno} ore")
        st.metric("Valore sociale generato", f"€ {valore_sociale:,.0f}")

        st.markdown("#### 🎯 SDGs Coperti")
        sdgs = ["SDG 1 — Povertà", "SDG 3 — Salute", "SDG 10 — Disuguaglianze",
                "SDG 11 — Città sostenibili", "SDG 13 — Clima"]
        for sdg in sdgs:
            st.markdown(f'<span class="sdg-badge">✅ {sdg}</span>', unsafe_allow_html=True)

    st.divider()

    if tipi:
        st.markdown("#### 👥 Profilo Giovani Partecipanti")
        st.bar_chart(tipi)

    # Export
    report_txt = f"""REPORT DI IMPATTO ESG — ATLAS MATCHING
Impact SB | {periodo}
Generato il: {datetime.now().strftime('%d/%m/%Y %H:%M')}

ATTIVITÀ PIATTAFORMA
Persone coinvolte: {persone}
Match generati: {n_match}
Score medio: {score_medio:.1f}/100

KPI SOCIALI
Ore assistenza stimate/anno: {ore_anno}
Valore sociale generato: € {valore_sociale:,.2f}

KPI AMBIENTALI
CO₂ risparmiata stimata/anno: {co2} kg

SDGs: SDG1, SDG3, SDG10, SDG11, SDG13
"""
    st.download_button(
        "📥 Scarica Report TXT",
        data=report_txt,
        file_name=f"report_esg_{periodo}.txt",
        mime="text/plain"
    )
