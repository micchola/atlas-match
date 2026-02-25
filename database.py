"""
Atlas Matching System — Modulo 1: Database SQLite
Impact SB | Co-Housing Intergenerazionale
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "atlas_matching.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Inizializza il database con le tabelle necessarie."""
    conn = get_connection()
    cursor = conn.cursor()

    # Tabella Anziani
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS anziani (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            eta INTEGER,
            citta TEXT NOT NULL,
            quartiere TEXT,
            stanze_disponibili INTEGER DEFAULT 1,
            esigenze TEXT,           -- es. "compagnia, spesa, accompagnamento"
            preferenze_genere TEXT,  -- "M", "F", "Indifferente"
            disponibilita_da DATE,
            contatto TEXT,
            note TEXT,
            creato_il TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabella Giovani
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS giovani (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            eta INTEGER,
            citta TEXT NOT NULL,
            quartiere TEXT,
            budget_max REAL,
            competenze TEXT,         -- es. "spesa, guida, assistenza, informatica"
            disponibilita_ore TEXT,  -- es. "mattina, sera, weekend"
            genere TEXT,             -- "M", "F"
            tipo TEXT,               -- "studente", "lavoratore", "ricercatore"
            contatto TEXT,
            note TEXT,
            creato_il TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabella Match
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS match (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            anziano_id INTEGER REFERENCES anziani(id),
            giovane_id INTEGER REFERENCES giovani(id),
            score REAL,              -- punteggio compatibilità 0-100
            stato TEXT DEFAULT 'proposto',  -- proposto, accettato, rifiutato, attivo
            data_match TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            note TEXT
        )
    """)

    # Tabella Report ESG
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS report_esg (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            periodo TEXT,            -- es. "2024-Q1"
            match_attivi INTEGER,
            ore_assistenza_stimate INTEGER,
            persone_coinvolte INTEGER,
            citta TEXT,
            generato_il TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Database inizializzato correttamente.")


def inserisci_anziano(dati: dict) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO anziani (nome, eta, citta, quartiere, stanze_disponibili,
                             esigenze, preferenze_genere, disponibilita_da, contatto, note)
        VALUES (:nome, :eta, :citta, :quartiere, :stanze_disponibili,
                :esigenze, :preferenze_genere, :disponibilita_da, :contatto, :note)
    """, dati)
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def inserisci_giovane(dati: dict) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO giovani (nome, eta, citta, quartiere, budget_max,
                             competenze, disponibilita_ore, genere, tipo, contatto, note)
        VALUES (:nome, :eta, :citta, :quartiere, :budget_max,
                :competenze, :disponibilita_ore, :genere, :tipo, :contatto, :note)
    """, dati)
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def get_tutti_anziani():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM anziani").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_tutti_giovani():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM giovani").fetchall()
    conn.close()
    return [dict(r) for r in rows]


if __name__ == "__main__":
    init_db()
