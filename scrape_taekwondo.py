#!/usr/bin/env python3
"""Agente Taekwondo – risultati World Taekwondo -> Notion (scheda 61)

Versione 0.6.3 (19/12/2026)
---------------------------
Legge dal sito ufficiale dei risultati di World Taekwondo
    https://results.worldtaekwondo.org/competitions
(è il sito che la pagina "RECORD & STATS" di worldtaekwondo.org mostra dentro un riquadro)
gli incontri delle gare SENIOR di combattimento dal 1/1/2025 e li scrive nel database Notion
"🦵 Agente Taekwondo", UNA RIGA PER INCONTRO, con il vincitore sempre come Player 1.

Novità della 0.6.3 (19/12/2026: gara nuova non scritta, «select option not found»)
  - Il 19/12/2026 i 234 incontri della gara nuova «Africa Open Solidarity 2026» sono stati rifiutati
    da Notion: l'opzione del select «Torneo» non esisteva e Notion non l'ha creata da solo (fino al
    13/12 lo faceva).
  - Correzione: prima di scrivere gli incontri di una gara, l'agente controlla se il suo nome è tra
    le opzioni di «Torneo»; se manca, la AGGIUNGE lui (rimandando a Notion tutte le opzioni già
    esistenti più quella nuova, così nessuna opzione va persa) e controlla che sia comparsa.
    Se Notion rifiuta, la gara si salta con un messaggio chiaro (invece di 234 errori uguali).

Novità della 0.6.2 (16/12/2026: righe nel cestino lette come se fossero vive)
  - Il lancio della 0.6.1 ha letto 30.250 righe (più di quelle presenti), ha trovato «nuovi 0» per
    la Wuxi Champions Series anche se ne mancavano alcune e ha tolto 10 righe invece di 9: la
    ricerca di Notion restituisce anche righe appena mandate nel CESTINO (archived / in_trash).
  - Correzioni: (1) le righe nel cestino si scartano sia nella lettura iniziale sia nel doppio
    controllo (avviso nel rapporto); (2) prima di mandare una riga nel cestino la pulizia RICONTROLLA
    una per una la riga da togliere e quella da tenere: procede solo se tutte e due sono vive
    (nel rapporto: «saltate al ricontrollo»).

Novità della 0.6.1 (16/12/2026: la pulizia ha tolto 4 righe che non erano doppie)
  - Causa trovata: Notion, leggendo a pagine di 100 righe SENZA un ordine fisso, a volte restituisce
    la STESSA riga due volte e ne salta altre. Ecco perché la lettura sembrava "incompleta" e perché
    la pulizia del 16/12 ha visto come doppia una riga che era unica: ha tenuto la riga e ha mandato
    nel cestino... la stessa riga (4 incontri della Wuxi Champions Series spariti).
  - Correzioni: (1) la lettura chiede a Notion un ORDINE FISSO (per «ID univoco»), così le pagine
    non si mescolano; (2) una riga già vista (stesso id di pagina) si scarta e si conta nel rapporto;
    (3) la pulizia non tocca mai la riga che decide di tenere e, se in un gruppo resta una sola riga
    vera, non fa nulla.

Novità della 0.6 (16/12/2026: righe doppie con lo stesso «ID univoco»)
  - A inizio lancio l'agente legge da Notion tutte le righe già scritte; ogni tanto Notion ne
    restituisce qualcuna in meno (es. 13/12/2026: 30.235 righe lette invece di almeno 30.240) e
    quelle righe venivano riscritte (Wuxi 2026 Grand Slam Champions Series: 9 righe doppie).
  - Nuovo DOPPIO CONTROLLO: prima di scrivere un incontro nuovo l'agente chiede a Notion se esiste
    già una riga con stessa gara, categoria, turno, vincitore, sconfitto e punteggio. Se c'è, non scrive.
    È una domanda per incontro nuovo (di solito poche al giorno). VERIFICA=false la spegne
    (solo per caricamenti molto grandi, quando il database è vuoto).
  - Nel rapporto: «righe trovate già in Notion al doppio controllo: N».

Novità della 0.5 (03/12/2026: incontri scritti due volte)
  - Il sito a volte cambia il codice (uuid) di tutti gli incontri di una gara già pubblicata
    (Astana GP Final 2026, Zagreb Open 2026) e in alcune gare elenca lo stesso incontro due volte
    con due codici diversi (China Open 2026, Giochi del Mediterraneo 2026, Fujairah 2026).
    Con il solo «ID univoco» questi incontri finivano due volte in Notion.
  - Nuovo controllo: oltre all'«ID univoco» si confronta la CHIAVE DEL CONTENUTO
    (gara + categoria + turno + vincitore + sconfitto + punteggio). Un incontro con la stessa chiave
    di una riga già presente (o già letta nello stesso lancio) non si scrive.
  - PULIZIA=true: trova le righe doppie già in Notion e ne tiene una sola per incontro
    (quella il cui codice è ancora sul sito; a parità, la più vecchia). Le altre vanno nel
    cestino di Notion (recuperabili per 30 giorni). Con DRY_RUN=true le elenca soltanto
    (pulizia_taekwondo.csv). Si usa solo a mano, mai dal cron (regola 10 del README).

Novità della 0.4 (dopo la prova completa del 28/11/2026: 27.608 incontri)
  - Categorie scritte in modo diverso ("MEN -58kg", "Men-54kg", "Women+73kg") riportate al formato
    "Men -58kg": prima circa 400 incontri senior venivano scartati (Combaxx 2025 ne aveva 0).
  - Decisione "Win by DSQ on Weigh In" (squalifica al peso) scritta come "DSQ"; riconosciuta anche PUN.
  - Nei punti dei round si saltano i round non disputati ("---").

Novità della 0.3.1: il campo SOLO_GARA accetta anche "solo_gara = roma-2026" (era la causa delle
prove con "gare 0": nel campo va scritto solo roma-2026).

Novità della 0.3 (dopo la prova su GitHub con "gare 0")
  - Date dell'elenco lette in più formati (anche "Nov 28 - 29, 2026"): se il sito le scrive in un
    altro modo, la 0.2 scartava tutte le gare senza dirlo.
  - Diagnosi nel rapporto: dimensione dell'elenco ricevuto, righe di gara trovate e, se nessuna gara
    viene scelta, le prime 10 gare con data, livello e link ai risultati.
  - SALVA_PAGINE=true: salva le prime 25 pagine scaricate (cartella pagine/ negli Artifacts),
    così Claude può vedere esattamente cosa riceve GitHub.

Novità della 0.2 rispetto alla 0.1
  - Controllo delle pagine scaricate: se una pagina arriva tagliata (manca la fine "</html>")
    viene riscaricata (requests non dà errore se la connessione si interrompe a metà).
  - Controllo dei conteggi: righe nella pagina contro righe lette; differenze nel rapporto.
  - Scrittura su Notion (solo righe nuove: nessuna modifica, nessuna cancellazione).
  - Per le gare principali apre anche la pagina di ogni incontro: punti dei round e codici WT.

Regole (scheda 61 §4 e §7, decise il 28/11/2026)
  - tutte le gare senior (Open compresi), escluse para, junior, cadetti, U21, club, universitari,
    militari, poomsae;
  - solo le 18 categorie senior; gli incontri a tavolino (WDR, DSQ, DQB) si scrivono con la
    loro Decisione (l'ELO li escluderà); gli incontri "anomali" del sito si scartano;
  - Data = ultimo giorno della gara (il sito non dà la data del singolo incontro).

Variabili (Secrets del repository): NOTION_TOKEN, NOTION_DATABASE_ID.
DRY_RUN=true (predefinito) = solo prova: legge Notion se può, NON scrive, e salva
prova_taekwondo.csv e rapporto_taekwondo.txt.
Altre variabili facoltative: DATA_INIZIO (AAAA-MM-GG), SOLO_GARA (pezzo dell'indirizzo della gara),
DETTAGLI (true/false: pagine dei singoli incontri per le gare principali), TEMPO_MAX_MINUTI,
PULIZIA (true/false: toglie i doppioni già scritti, vedi sopra),
VERIFICA (true/false, predefinito true: doppio controllo in Notion prima di ogni scrittura).

Uso
---
  DRY_RUN=true  python scrape_taekwondo.py                          prova
  DRY_RUN=false python scrape_taekwondo.py                          scrittura su Notion
  SOLO_GARA=roma-2026 python scrape_taekwondo.py                    una sola gara
  python scrape_taekwondo.py --da-file pagina.html                  analizza una pagina salvata (collaudo)
"""
import argparse
import csv
import os
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup

CARTELLA = Path(__file__).resolve().parent
AVVIO = time.monotonic()

# ====================================================================== IMPOSTAZIONI
SITO = "https://results.worldtaekwondo.org"
DATA_INIZIO = os.getenv("DATA_INIZIO", "").strip() or "2025-01-01"
# Pezzo dell'indirizzo della gara (es. "roma-2026"). Se nel campo si scrive anche il nome del campo
# ("solo_gara = roma-2026") o si mettono le virgolette, lo script li toglie da solo.
SOLO_GARA = re.sub(r"^\s*solo_gara\s*[=:]\s*", "", os.getenv("SOLO_GARA", ""), flags=re.I)
SOLO_GARA = SOLO_GARA.strip().strip("'\"").strip().lower()
DETTAGLI = os.getenv("DETTAGLI", "true").strip().lower() != "false"
# Diagnosi: salva nella cartella "pagine" le prime pagine scaricate così come arrivano a GitHub
# (finiscono negli Artifacts del workflow, per controllarle con Claude).
SALVA_PAGINE = os.getenv("SALVA_PAGINE", "false").strip().lower() == "true"
MAX_PAGINE_SALVATE = 25
PAUSA = 1.0                          # secondi tra una richiesta e l'altra al sito WT
PAUSA_NOTION = 0.35                  # secondi tra una scrittura e l'altra su Notion
# Il primo caricamento (circa 28.000 righe) dura più di un lancio: lo script si ferma da solo
# prima del limite di GitHub e il lancio successivo riprende da dove era arrivato.
TEMPO_MAX_MINUTI = float(os.getenv("TEMPO_MAX_MINUTI", "").strip() or 330)

NOTION_TOKEN = os.getenv("NOTION_TOKEN", "").strip()
_grezzo = os.getenv("NOTION_DATABASE_ID", "").strip().replace("-", "")
_trovato = re.search(r"[0-9a-fA-F]{32}", _grezzo)
DATABASE_ID = _trovato.group(0) if _trovato else _grezzo
DRY_RUN = os.getenv("DRY_RUN", "true").strip().lower() != "false"
# NOVITÀ 0.5: pulizia dei doppioni già scritti in Notion (solo se chiesta esplicitamente)
PULIZIA = os.getenv("PULIZIA", "false").strip().lower() == "true"
# NOVITÀ 0.6: doppio controllo in Notion prima di scrivere ogni incontro nuovo (acceso se non si dice il contrario)
VERIFICA = os.getenv("VERIFICA", "true").strip().lower() != "false"

INTESTAZIONI = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/130.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en",
}
NOTION_HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": "2022-06-28",            # stessa versione degli agenti scherma e shooting
    "Content-Type": "application/json",
}

# Tipo di gara come lo scrive il sito (classe "grp-..." della riga nell'elenco)
TIPI_SITO = {"og": "Giochi Olimpici", "wc": "Campionati del Mondo", "gp": "Grand Prix",
             "gpc": "Grand Prix Challenge", "gs": "Grand Slam", "rec": "Riconosciuta"}

# Gare da scartare sempre: non sono senior di combattimento
ESCLUSE = re.compile(r"para|junior|cadet|under[ -]?21|u-?21|youth|poomsae|club|university|"
                     r"universiade|fisu|military|cism|beach|veteran|master", re.I)

# Le "Riconosciute" sono di tanti tipi: le divido guardando il nome (prima regola che corrisponde)
LIVELLI_RICONOSCIUTE = [
    (re.compile(r"president'?s?.? cup", re.I), "President's Cup"),
    (re.compile(r"(european|pan american|african|oceania|asian) (senior )?(taekwondo )?champion|"
                r"european senior|olympic weight categories|oceania championships", re.I),
     "Campionati continentali"),
    (re.compile(r"games", re.I), "Giochi multisport"),
    (re.compile(r"open|cup|trophy", re.I), "Open"),
]

# Gare per cui si apre anche la pagina di ogni incontro (punti dei round e codici WT).
# Gli Open e le President's Cup sono troppi (circa 23.000 incontri): solo i nomi.
LIVELLI_DETTAGLIO = {"Giochi Olimpici", "Campionati del Mondo", "Grand Prix Final", "Grand Prix",
                     "Grand Slam", "Grand Prix Challenge", "Campionati continentali", "Giochi multisport"}

# Nomi dei turni (stessa convenzione dell'agente scherma, scheda 10 §5.5)
TURNI = {"F": "Finale", "SF": "Semifinale", "QF": "Quarti di finale",
         "BMC": "Finale 3° posto", "BRZ": "Finale 3° posto"}

# Categorie olimpiche (LA28 usa le stesse 8 di Parigi 2024) e categorie senior
OLIMPICHE = {"Men -58kg", "Men -68kg", "Men -80kg", "Men +80kg",
             "Women -49kg", "Women -57kg", "Women -67kg", "Women +67kg"}
# Le 16 dei Mondiali più le 2 olimpiche più pesanti. Alcuni Open (es. China Open 2025) mettono
# nella stessa gara anche cadetti e junior ("Boys", "Girls", "Men -48kg"...): quegli incontri
# vengono scartati. -63 e -68 kg uomini esistono anche tra i junior [DA VERIFICARE nelle gare miste].
CATEGORIE_SENIOR = OLIMPICHE | {
    "Men -54kg", "Men -63kg", "Men -74kg", "Men -87kg", "Men +87kg",
    "Women -46kg", "Women -53kg", "Women -62kg", "Women -73kg", "Women +73kg"}

RE_CATEGORIA = re.compile(r"^\s*(men|women)\s*([+-])\s*(\d+)\s*kg\s*$", re.I)


def normalizza_categoria(testo_cat):
    """Scrive la categoria sempre nello stesso modo: 'MEN -58kg', 'Men-58kg', 'men - 58 KG' -> 'Men -58kg'.
    Alcune gare (Europei-Africani 2026, Combaxx 2025, CJ Viet Nam Open 2025...) usano maiuscole o
    spazi diversi: senza questa correzione i loro incontri senior venivano scartati.
    I nomi che non sono 'Men/Women ±NNkg' (es. 'Boys -45kg') restano come sono e vengono scartati."""
    m = RE_CATEGORIA.match(testo_cat or "")
    if not m:
        return testo_cat
    return f"{m.group(1).capitalize()} {m.group(2)}{int(m.group(3))}kg"


# Decisioni: PTF punti, RSC l'arbitro ferma l'incontro, PTG distacco, SUP superiorità,
# PUN dichiarazione di sanzione (troppi gam-jeom: incontro disputato), WDR ritiro,
# DSQ/DQB squalifica. WDR, DSQ e DQB sono "a tavolino": si scrivono, l'ELO li escluderà.
DECISIONI_A_TAVOLINO = {"WDR", "DSQ", "DQB"}


def normalizza_decisione(testo_dec):
    """Codici della decisione sempre corti (vanno in un select di Notion).
    'Win by DSQ on Weigh In' (squalifica al peso, incontro non disputato) -> 'DSQ'."""
    t = pulisci(testo_dec)
    if re.fullmatch(r"[A-Z]{2,4}", t):
        return t
    if re.search(r"\bDSQ\b|disqualif", t, re.I):
        return "DSQ"
    if re.search(r"withdr", t, re.I):
        return "WDR"
    return t[:20]

# Nomi ESATTI delle colonne del db "🦵 Agente Taekwondo" (creato da Claude il 28/11/2026, scheda 61 §6)
COLONNE = {
    "titolo": "Incontro", "p1": "Player 1", "noc1": "NOC 1", "id1": "ID WT 1",
    "p2": "Player 2", "noc2": "NOC 2", "id2": "ID WT 2", "gender": "Gender", "categoria": "Categoria",
    "score": "Score", "round": "Round", "decisione": "Decisione", "turno": "Turno", "torneo": "Torneo",
    "livello": "Livello", "data": "Data", "fonte": "Fonte", "uid": "ID univoco",
}

MESI = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}

_righe_log = []


def log(testo=""):
    """Stampa a video e conserva la riga per rapporto_taekwondo.txt."""
    print(testo, flush=True)
    _righe_log.append(str(testo))


def minuti():
    return (time.monotonic() - AVVIO) / 60


# ====================================================================== SITO WORLD TAEKWONDO
_sessione = requests.Session()
_sessione.headers.update(INTESTAZIONI)
richieste = Counter()                  # ok, incomplete (pagine tagliate e riscaricate), errori
_salvate = []


def salva_pagina(url, testo_pagina, nota=""):
    """Con SALVA_PAGINE=true conserva la pagina in pagine/NN_nome.html (massimo 25 pagine)."""
    if not SALVA_PAGINE or len(_salvate) >= MAX_PAGINE_SALVATE:
        return
    cartella = CARTELLA / "pagine"
    cartella.mkdir(exist_ok=True)
    nome = re.sub(r"[^a-z0-9]+", "_", url.lower().split("worldtaekwondo.org")[-1]).strip("_")[:80] or "home"
    file = cartella / f"{len(_salvate) + 1:02d}_{nome}{nota}.html"
    file.write_text(testo_pagina, encoding="utf-8")
    _salvate.append(file.name)


def scarica(url):
    """Scarica una pagina del sito; riprova fino a 4 volte. None se 404 o se non arriva intera.

    Una pagina è "intera" se contiene la chiusura </html>: se la connessione si interrompe a metà,
    requests restituisce il pezzo arrivato SENZA dare errore.
    """
    for tentativo in range(4):
        try:
            r = _sessione.get(url, timeout=60)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            completa = "</html>" in r.text[-3000:].lower()
            salva_pagina(url, r.text, "" if completa else "_TAGLIATA")
            if not completa:
                richieste["incomplete"] += 1
                log(f"    pagina arrivata tagliata ({len(r.text)} caratteri), la riscarico: {url}")
                time.sleep(5 + 5 * tentativo)
                continue
            richieste["ok"] += 1
            return r.text
        except requests.RequestException as e:
            if tentativo == 3:
                log(f"    ERRORE su {url}: {e}")
            time.sleep(3 + 3 * tentativo)
        finally:
            time.sleep(PAUSA)
    richieste["errori"] += 1
    return None


def leggi_date(testo):
    """Trasforma le date dell'elenco in (inizio, fine). Accetta più formati:
    '28 - 29 Nov 2026', '27 Nov 2026', '30 Nov - 2 Dec 2026', '28 Dec 2025 - 3 Jan 2026'
    e anche quelli all'americana 'Nov 28 - 29, 2026', 'Nov 30 - Dec 2, 2026', '2026-11-28'.
    """
    t = re.sub(r"\s+", " ", testo).strip()
    iso = re.findall(r"(\d{4})-(\d{2})-(\d{2})", t)
    if iso:                                   # formato AAAA-MM-GG
        try:
            d = [date(int(a), int(m), int(g)) for a, m, g in iso]
            return d[0], d[-1]
        except ValueError:
            return None, None
    anni = re.findall(r"\b(\d{4})\b", t)
    if not anni:
        return None, None
    anno = int(anni[-1])                       # l'anno scritto per ultimo è quello della fine
    senza_anni = re.sub(r"\b\d{4}\b", " ", t)
    giorni = [int(g) for g in re.findall(r"\b(\d{1,2})\b", senza_anni)]
    mesi = [MESI[m.lower()[:3]] for m in re.findall(r"[A-Za-z]{3,}", senza_anni) if m.lower()[:3] in MESI]
    if not giorni or not mesi:
        return None, None
    g1, g2 = giorni[0], giorni[-1]
    m1, m2 = mesi[0], mesi[-1]                 # un solo mese: vale per tutti e due i giorni
    try:
        inizio = date(anno, m1, g1)
        fine = date(anno, m2, g2)
    except ValueError:
        return None, None
    if fine < inizio:        # gara a cavallo di fine anno: l'anno scritto è quello della fine
        inizio = date(anno - 1, m1, g1)
    return inizio, fine


def livello_di(tipo, nome):
    """Livello della gara dal tipo del sito e dal nome. None = gara da scartare."""
    if ESCLUSE.search(nome):
        return None
    if tipo == "gp" and re.search(r"final", nome, re.I):
        return "Grand Prix Final"
    if tipo != "rec":
        return TIPI_SITO.get(tipo, tipo)
    for regola, livello in LIVELLI_RICONOSCIUTE:
        if regola.search(nome):
            return livello
    return "Altra riconosciuta"


def pulisci(testo_):
    return re.sub(r"\s+", " ", (testo_ or "").replace("\xa0", " ")).strip()


def testo_cella(cella):
    return pulisci(cella.get_text(" "))


def elenco_gare():
    """Tutte le gare dell'elenco del sito, con date, tipo e link ai risultati."""
    html = scarica(f"{SITO}/competitions")
    if html is None:
        sys.exit("ERRORE: l'elenco delle gare non è leggibile: il sito non risponde ai server di GitHub.")
    soup = BeautifulSoup(html, "html.parser")
    log(f"Elenco gare ricevuto: {len(html)} caratteri · righe di gara (grp-): "
        f"{len(soup.select('tr[class*=grp-]'))} · titolo pagina: "
        f"'{pulisci(soup.title.get_text()) if soup.title else '(nessuno)'}'")
    gare = []
    for riga in soup.select("tr[class*='grp-']"):
        tipo = next((c[4:] for c in riga.get("class", []) if c.startswith("grp-")), "")
        celle = riga.find_all("td")
        if not celle:
            continue
        img = riga.find("img")
        nome = (img.get("alt") if img else "") or ""
        if not nome and len(celle) > 2:
            nome = testo_cella(celle[2])
        inizio, fine = leggi_date(celle[0].get_text(" "))
        link = next((a["href"] for a in riga.find_all("a", href=True)
                     if re.search(r"/competitions/[^/]+/results$", a["href"])), None)
        live = next((a["href"] for a in riga.find_all("a", href=True)
                     if a["href"].endswith("/live")), None)
        indirizzo = link or live or ""
        gare.append({"tipo": tipo, "nome": pulisci(nome), "inizio": inizio, "fine": fine,
                     "url": link, "slug": indirizzo.rstrip("/").split("/")[-2] if indirizzo else ""})
    return gare


def leggi_incontri(html, gara, livello):
    """Legge la pagina 'Match results' di una gara: un elemento per incontro.

    Restituisce (incontri, righe_nella_pagina): il secondo numero serve per il controllo.
    """
    righe_grezze = html.count('class="rowlink')
    # Nel codice del sito, dopo la bandiera del primo atleta, c'è un "</div>" di troppo:
    # i browser lo ignorano, ma il lettore di Python chiuderebbe la riga a metà. Lo tolgo.
    html = re.sub(r"(<span>[^<]{2,4}</span>)\s*</div>", r"\1", html)
    soup = BeautifulSoup(html, "html.parser")
    incontri, turno, categoria = [], "", ""
    fine = gara["fine"].isoformat() if gara["fine"] else ""
    for riga in soup.select("tr.rowlink"):
        c = riga.find_all("td")
        if len(c) < 8:
            continue
        # turno e categoria sono scritti solo sulla prima riga di ogni gruppo: li "trascino" sotto
        turno = testo_cella(c[0]) or turno
        categoria = normalizza_categoria(testo_cella(c[1])) or categoria
        noc_a, nome_a, nome_b, noc_b = testo_cella(c[2]), testo_cella(c[3]), testo_cella(c[6]), testo_cella(c[7])
        vince_a = "winner" in (c[3].get("class") or [])
        vince_b = "winner" in (c[6].get("class") or [])
        numeri = [testo_cella(s) for s in c[4].find_all("span")]
        if len(numeri) < 2:
            numeri = (re.findall(r"\d+", testo_cella(c[4])) + ["", ""])[:2]
        uuid = re.search(r"/results/([0-9a-f-]{36})", riga.get("onclick", ""))
        uuid = uuid.group(1) if uuid else ""
        if not (vince_a or vince_b):
            esito = "senza vincitore"
        elif (vince_a and vince_b) or nome_a == nome_b:
            esito = "anomalo"          # es. Bangkok 2025: stesso atleta da tutte e due le parti
        else:
            esito = "ok"
        # il vincitore va sempre come Player 1 (come nella scherma)
        invertito = vince_b and not vince_a
        if invertito:
            p1, n1, p2, n2, s1, s2 = nome_b, noc_b, nome_a, noc_a, numeri[1], numeri[0]
        else:
            p1, n1, p2, n2, s1, s2 = nome_a, noc_a, nome_b, noc_b, numeri[0], numeri[1]
        genere = "Men" if categoria.startswith("Men") else "Women" if categoria.startswith("Women") else ""
        dim = re.fullmatch(r"R(\d+)", turno)
        incontri.append({
            "ID univoco": f"{gara['slug']}|{uuid}",
            "Torneo": gara["nome"], "Livello": livello, "Data": fine,
            "Categoria": categoria, "Olimpica": "sì" if categoria in OLIMPICHE else "no",
            "Gender": genere, "Codice turno": turno,
            "Turno": TURNI.get(turno) or (f"Tabellone da {dim.group(1)}" if dim else turno),
            "Player 1": p1, "NOC 1": n1, "ID WT 1": "", "Player 2": p2, "NOC 2": n2, "ID WT 2": "",
            "Score": f"{s1}-{s2}", "Round": "", "Decisione": normalizza_decisione(testo_cella(c[5])), "Esito": esito,
            "Fonte": f"{gara['url']}/{uuid}" if uuid else gara["url"], "_invertito": invertito,
        })
    return incontri, righe_grezze


def leggi_dettaglio(html):
    """Pagina di un incontro: punti di ogni round e codici profilo WT, nell'ordine del sito
    (prima l'atleta di sinistra, poi quello di destra)."""
    soup = BeautifulSoup(html, "html.parser")
    rounds = []
    for tr in soup.select("tr.match-detail-round-score"):
        td = [testo_cella(x) for x in tr.find_all("td")]
        # (punti sinistra, R1, punti destra); i round non disputati ("---") si saltano
        if len(td) >= 3 and (td[0].isdigit() or td[2].isdigit()):
            rounds.append((td[0], td[1], td[2]))
    profili = [a["href"].rstrip("/").split("/")[-1] for a in soup.select("a.btn-profile[href]")]
    return rounds, profili


def completa_con_dettaglio(inc):
    """Aggiunge 'Round' (vincitore per primo) e 'ID WT 1/2' leggendo la pagina dell'incontro."""
    html = scarica(inc["Fonte"])
    if not html:
        return False
    rounds, profili = leggi_dettaglio(html)
    inv = inc["_invertito"]
    inc["Round"] = " · ".join(f"{d}-{s}" if inv else f"{s}-{d}" for s, _, d in rounds)
    if len(profili) >= 2:
        inc["ID WT 1"], inc["ID WT 2"] = (profili[1], profili[0]) if inv else (profili[0], profili[1])
    return True


# ====================================================================== NOTION
def notion(metodo, percorso, **kwargs):
    """Chiamata all'API di Notion; riprova se Notion è occupato (429) o in errore (5xx)."""
    r = None
    for tentativo in range(5):
        r = requests.request(metodo, "https://api.notion.com/v1" + percorso,
                             headers=NOTION_HEADERS, timeout=60, **kwargs)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(float(r.headers.get("Retry-After", 2)) + tentativo)
            continue
        break
    if r.status_code == 404:
        raise RuntimeError("Notion non trova il database: aprilo, ••• → Connessioni, "
                           "aggiungi la connessione «Agente Squash».")
    if not r.ok:
        raise RuntimeError(f"Notion ha risposto {r.status_code}: {r.text[:400]}")
    return r.json()


def controlla_colonne():
    """Si ferma se nel database manca una colonna con il nome esatto della scheda 61."""
    props = notion("GET", f"/databases/{DATABASE_ID}")["properties"]
    mancanti = [c for c in COLONNE.values() if c not in props]
    if mancanti:
        sys.exit("ERRORE: nel database non trovo le colonne: " + ", ".join(mancanti)
                 + ". Colonne presenti: " + ", ".join(props))


def nome_select(valore):
    """Il nome come finisce davvero in un select di Notion (stesse regole di scelta())."""
    return str(valore).replace(",", " ")[:100]


def assicura_opzione_torneo(nome_gara):
    """NOVITÀ 0.6.3 · Si assicura che il nome della gara sia un'opzione del select «Torneo».

    Notion non sempre crea da solo le opzioni nuove (19/12/2026: «select option not found»).
    Se manca, la aggiunge mandando TUTTE le opzioni già presenti (con il loro id e colore) più
    quella nuova: così nessuna opzione esistente viene toccata. Poi rilegge e controlla.
    Restituisce True se l'opzione c'è (o è stata aggiunta), False se Notion la rifiuta.
    """
    nome = nome_select(nome_gara)
    colonna = COLONNE["torneo"]
    prop = notion("GET", f"/databases/{DATABASE_ID}")["properties"][colonna]
    opzioni = prop["select"]["options"]
    if any(o["name"] == nome for o in opzioni):
        return True
    nuove = [{"id": o["id"], "name": o["name"], "color": o.get("color", "default")} for o in opzioni]
    nuove.append({"name": nome})
    try:
        notion("PATCH", f"/databases/{DATABASE_ID}",
               json={"properties": {colonna: {"select": {"options": nuove}}}})
    except RuntimeError as e:
        log(f"      ERRORE: non riesco ad aggiungere «{nome}» alle opzioni di «{colonna}»: {e}")
        return False
    # controllo: l'opzione nuova c'è e quelle vecchie ci sono ancora tutte
    dopo = notion("GET", f"/databases/{DATABASE_ID}")["properties"][colonna]["select"]["options"]
    nomi_dopo = {o["name"] for o in dopo}
    if nome not in nomi_dopo or not {o["name"] for o in opzioni} <= nomi_dopo:
        log(f"      ERRORE: dopo l'aggiunta le opzioni di «{colonna}» non tornano: gara saltata.")
        return False
    log(f"      Aggiunta l'opzione «{nome}» al select «{colonna}» ({len(opzioni)} → {len(dopo)} opzioni)")
    return True


LIMITE_NOTION = 10000   # una ricerca dell'API Notion restituisce al massimo 10.000 righe (regola 11 del README)


def chiave_contenuto(slug, categoria, turno, p1, p2, score):
    """NOVITÀ 0.5 · 'Impronta' di un incontro che non dipende dal codice (uuid) del sito:
    gara + categoria + turno + vincitore + sconfitto + punteggio, senza maiuscole e spazi doppi.
    Due righe con la stessa impronta sono lo stesso incontro, anche se il sito ha cambiato il codice."""
    parti = [slug, categoria, turno, p1, p2, score]
    return "|".join(pulisci(x).lower() for x in parti)


def chiave_di(inc):
    """Impronta di un incontro appena letto dal sito (slug = parte dell'ID univoco prima di '|')."""
    return chiave_contenuto(inc["ID univoco"].split("|")[0], inc["Categoria"], inc["Turno"],
                            inc["Player 1"], inc["Player 2"], inc["Score"])


def nel_cestino(pagina):
    """NOVITÀ 0.6.2 · True se la pagina è nel cestino di Notion (la ricerca a volte la restituisce ancora)."""
    return bool(pagina.get("archived") or pagina.get("in_trash"))


def _testo_prop(pagina, nome):
    """Legge una proprietà di testo, titolo o select di una pagina Notion come testo semplice."""
    p = pagina["properties"].get(nome) or {}
    if p.get("type") == "select":
        return (p.get("select") or {}).get("name", "") or ""
    parti = p.get("rich_text") or p.get("title") or []
    return "".join(x.get("plain_text", "") for x in parti)


def righe_notion():
    """Tutte le righe già in Notion, con ID univoco, impronta, id della pagina e data di creazione.

    Per il limite delle 10.000 righe la lettura è divisa per Categoria (18 ricerche da circa
    1.500 righe). Se una arrivasse al limite, lo script si ferma invece di creare doppioni.
    """
    righe = []
    viste = set()            # NOVITÀ 0.6.1: id delle pagine Notion già lette (Notion può ripeterle)
    ripetute = cestino = 0
    for categoria in sorted(CATEGORIE_SENIOR):
        n, cursore = 0, None
        while True:
            corpo = {"page_size": 100,
                     "filter": {"property": COLONNE["categoria"], "select": {"equals": categoria}},
                     # NOVITÀ 0.6.1: ordine fisso. Senza un ordine, tra una pagina di 100 righe e la
                     # successiva Notion può rimescolare: alcune righe arrivano due volte, altre mai.
                     "sorts": [{"property": COLONNE["uid"], "direction": "ascending"}]}
            if cursore:
                corpo["start_cursor"] = cursore
            dati = notion("POST", f"/databases/{DATABASE_ID}/query", json=corpo)
            for pagina in dati["results"]:
                if pagina["id"] in viste:       # NOVITÀ 0.6.1: la stessa riga restituita due volte
                    ripetute += 1
                    continue
                viste.add(pagina["id"])
                if nel_cestino(pagina):         # NOVITÀ 0.6.2: riga nel cestino, non conta
                    cestino += 1
                    continue
                uid = _testo_prop(pagina, COLONNE["uid"])
                if uid:
                    righe.append({
                        "pagina": pagina["id"], "uid": uid, "creata": pagina.get("created_time", ""),
                        "chiave": chiave_contenuto(uid.split("|")[0], categoria,
                                                   _testo_prop(pagina, COLONNE["turno"]),
                                                   _testo_prop(pagina, COLONNE["p1"]),
                                                   _testo_prop(pagina, COLONNE["p2"]),
                                                   _testo_prop(pagina, COLONNE["score"])),
                        "descr": f"{_testo_prop(pagina, COLONNE['torneo'])} | {categoria} | "
                                 f"{_testo_prop(pagina, COLONNE['turno'])} | {_testo_prop(pagina, COLONNE['titolo'])}",
                    })
                n += 1
            if not dati.get("has_more"):
                break
            cursore = dati["next_cursor"]
        if n >= LIMITE_NOTION:
            sys.exit(f"ERRORE: {categoria}: {n} righe, è il limite di Notion. Va divisa ancora la lettura.")
    if ripetute:
        log(f"ATTENZIONE: Notion ha restituito {ripetute} righe due volte durante la lettura (scartate).")
    if cestino:
        log(f"ATTENZIONE: Notion ha restituito {cestino} righe che sono nel cestino (scartate).")
    return righe


def pulisci_doppioni(righe, uid_sul_sito, slug_letti):
    """NOVITÀ 0.5 · Righe con la stessa impronta: ne tiene UNA e manda le altre nel cestino di Notion.

    Quale tenere: quella il cui ID univoco è ancora sul sito (così 'Fonte' porta alla pagina giusta);
    se sono più d'una o nessuna, la più vecchia. Si guardano solo le gare lette in questo lancio.
    Con DRY_RUN=true non tocca nulla: elenca le righe in pulizia_taekwondo.csv.
    Restituisce (doppioni trovati, righe spostate nel cestino, errori).
    """
    gruppi = defaultdict(list)
    for r_ in righe:
        if r_["uid"].split("|")[0] in slug_letti:
            gruppi[r_["chiave"]].append(r_)
    da_togliere = []
    for lista in gruppi.values():
        # NOVITÀ 0.6.1: una pagina Notion conta una volta sola, anche se la lettura l'avesse ripetuta
        uniche = list({x["pagina"]: x for x in lista}.values())
        if len(uniche) < 2:
            continue
        # ordine: prima le righe ancora sul sito, poi la più vecchia -> la prima si tiene
        uniche.sort(key=lambda x: (x["uid"] not in uid_sul_sito, x["creata"], x["pagina"]))
        tieni = uniche[0]
        # sicurezza: la riga che si tiene non va MAI nel cestino
        da_togliere.extend((x, tieni) for x in uniche[1:] if x["pagina"] != tieni["pagina"])
    with open(CARTELLA / "pulizia_taekwondo.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Riga da togliere", "ID univoco da togliere", "Creata il", "ID univoco che resta", "Incontro"])
        for x, tieni in da_togliere:
            w.writerow([x["pagina"], x["uid"], x["creata"][:16], tieni["uid"], x["descr"]])
    per_gara = Counter(x["descr"].split(" | ")[0] for x, _ in da_togliere)
    log(f"\nPULIZIA · righe doppie da togliere: {len(da_togliere)}"
        + (" (solo elenco: è una prova)" if DRY_RUN else ""))
    for gara, n in per_gara.most_common():
        log(f"  · {gara}: {n}")
    tolte = errori = 0
    if DRY_RUN:
        return len(da_togliere), 0, 0
    saltate = 0
    for x, tieni in da_togliere:
        try:
            # NOVITÀ 0.6.2: ricontrollo una per una, direttamente sulla pagina, prima di toccare qualcosa:
            # si toglie solo se la riga da togliere E quella da tenere sono vive e sono due righe diverse.
            if x["pagina"] == tieni["pagina"] or \
               nel_cestino(notion("GET", f"/pages/{x['pagina']}")) or \
               nel_cestino(notion("GET", f"/pages/{tieni['pagina']}")):
                saltate += 1
                continue
            # "archived": true = la pagina va nel cestino di Notion (si recupera per 30 giorni)
            notion("PATCH", f"/pages/{x['pagina']}", json={"archived": True})
            tolte += 1
            time.sleep(PAUSA_NOTION)
        except RuntimeError as e:
            log(f"      Errore nel togliere {x['uid']}: {e}")
            errori += 1
    log(f"PULIZIA · righe spostate nel cestino di Notion: {tolte} · saltate al ricontrollo: {saltate} · "
        f"errori: {errori}")
    return len(da_togliere), tolte, errori


def testo(v):
    return {"rich_text": [{"text": {"content": str(v)[:2000]}}] if v else []}


def scelta(v):
    return {"select": {"name": str(v).replace(",", " ")[:100]} if v else None}


def gia_in_notion(r):
    """NOVITÀ 0.6 · Doppio controllo prima di scrivere: chiede a Notion se c'è già una riga con
    stessa gara, categoria, turno, vincitore, sconfitto e punteggio.

    Serve perché la lettura iniziale di tutte le righe (righe_notion) a volte torna incompleta:
    senza questo controllo le righe "dimenticate" da Notion venivano scritte una seconda volta.
    I valori sono trasformati come in crea_riga (es. le virgole tolte dal nome del torneo),
    così il confronto avviene con quello che c'è davvero in Notion.
    """
    def uguale_select(colonna, valore):
        return {"property": COLONNE[colonna], "select": {"equals": str(valore).replace(",", " ")[:100]}}

    def uguale_testo(colonna, valore):
        return {"property": COLONNE[colonna], "rich_text": {"equals": str(valore)[:2000]}}

    corpo = {"page_size": 1, "filter": {"and": [
        uguale_select("torneo", r["Torneo"]), uguale_select("categoria", r["Categoria"]),
        uguale_select("turno", r["Turno"]),
        uguale_testo("p1", r["Player 1"]), uguale_testo("p2", r["Player 2"]),
        uguale_testo("score", r["Score"]),
    ]}}
    corpo["page_size"] = 10
    dati = notion("POST", f"/databases/{DATABASE_ID}/query", json=corpo)
    # NOVITÀ 0.6.2: contano solo le righe vive (non quelle nel cestino)
    return any(not nel_cestino(p) for p in dati.get("results", []))


def crea_riga(r):
    """Scrive una riga nuova nel database (non modifica e non cancella mai righe esistenti)."""
    props = {
        COLONNE["titolo"]: {"title": [{"text": {"content": f"{r['Player 1']} vs {r['Player 2']}"[:2000]}}]},
        COLONNE["p1"]: testo(r["Player 1"]), COLONNE["noc1"]: testo(r["NOC 1"]), COLONNE["id1"]: testo(r["ID WT 1"]),
        COLONNE["p2"]: testo(r["Player 2"]), COLONNE["noc2"]: testo(r["NOC 2"]), COLONNE["id2"]: testo(r["ID WT 2"]),
        COLONNE["gender"]: scelta(r["Gender"]), COLONNE["categoria"]: scelta(r["Categoria"]),
        COLONNE["score"]: testo(r["Score"]), COLONNE["round"]: testo(r["Round"]),
        COLONNE["decisione"]: scelta(r["Decisione"]), COLONNE["turno"]: scelta(r["Turno"]),
        COLONNE["torneo"]: scelta(r["Torneo"]), COLONNE["livello"]: scelta(r["Livello"]),
        COLONNE["data"]: {"date": {"start": r["Data"]} if r["Data"] else None},
        COLONNE["fonte"]: {"url": r["Fonte"] or None},
        COLONNE["uid"]: testo(r["ID univoco"]),
    }
    notion("POST", "/pages", json={"parent": {"database_id": DATABASE_ID}, "properties": props})


# ====================================================================== GIRO COMPLETO
COLONNE_CSV = ["ID univoco", "Torneo", "Livello", "Data", "Categoria", "Olimpica", "Gender", "Codice turno",
               "Turno", "Player 1", "NOC 1", "ID WT 1", "Player 2", "NOC 2", "ID WT 2", "Score", "Round",
               "Decisione", "Esito", "Fonte"]


def esegui():
    limite = datetime.strptime(DATA_INIZIO, "%Y-%m-%d").date()
    oggi = date.today()
    righe = []
    if not DRY_RUN:
        if not NOTION_TOKEN or not DATABASE_ID:
            sys.exit("ERRORE: mancano NOTION_TOKEN o NOTION_DATABASE_ID (Secrets del repository).")
        controlla_colonne()
        righe = righe_notion()
        log(f"Righe già presenti in Notion: {len(righe)}")
    elif NOTION_TOKEN and DATABASE_ID:
        try:                                            # in prova leggo Notion solo per contare i nuovi
            controlla_colonne()
            righe = righe_notion()
            log(f"(prova) Righe già presenti in Notion: {len(righe)}")
        except (RuntimeError, SystemExit) as e:
            log(f"(prova) Notion non letto: {e}")
    gia = {r_["uid"] for r_ in righe}                   # ID univoci già scritti
    gia_chiavi = {r_["chiave"] for r_ in righe}         # NOVITÀ 0.5: impronte già scritte
    if PULIZIA and not righe:
        sys.exit("ERRORE: PULIZIA chiesta ma Notion non è stato letto (mancano i Secrets?).")

    gare = elenco_gare()
    log(f"Gare nell'elenco del sito (tutti gli anni): {len(gare)} · lette quelle dal {limite:%d/%m/%Y}")
    scelte, scartate = [], Counter()
    for g in gare:
        if not g["inizio"] or g["inizio"] < limite or g["inizio"] > oggi:
            continue
        if SOLO_GARA and SOLO_GARA not in (g["slug"] + " " + g["nome"]).lower():
            continue
        liv = livello_di(g["tipo"], g["nome"])
        if liv is None:
            scartate["non senior / non combattimento"] += 1
            continue
        if not g["url"]:
            scartate["senza pagina dei risultati"] += 1
            log(f"  · senza pagina dei risultati (in corso o non pubblicata): {g['nome']} ({g['inizio']})")
            continue
        scelte.append((g, liv))
    log(f"Gare da leggere: {len(scelte)} · scartate: {dict(scartate) or 'nessuna'}\n")
    if not scelte:
        # Diagnosi: mostro cosa è arrivato davvero dall'elenco del sito
        recenti = [g for g in gare if g["inizio"] and g["inizio"] >= limite]
        log("ATTENZIONE: nessuna gara da leggere. Diagnosi dell'elenco ricevuto:")
        log(f"  gare con data dal {limite:%d/%m/%Y}: {len(recenti)} · gare senza data leggibile: "
            f"{sum(1 for g in gare if not g['inizio'])} · filtro SOLO_GARA: '{SOLO_GARA or '(vuoto)'}'")
        for g in (recenti or gare)[:10]:
            log(f"  · tipo={g['tipo']} inizio={g['inizio']} nome='{g['nome'][:60]}' "
                f"slug='{g['slug']}' risultati={'sì' if g['url'] else 'NO'} "
                f"livello={livello_di(g['tipo'], g['nome'])}")

    uscita, cat_scartate, anomali = [], Counter(), []
    controlli, per_livello = [], defaultdict(lambda: [0, 0])
    scritte = errori = dettagli_letti = 0
    doppi_sito = doppi_notion = 0                       # NOVITÀ 0.5: contatori dei doppioni evitati
    doppi_verifica = 0                                  # NOVITÀ 0.6: righe trovate al doppio controllo
    uid_sul_sito, slug_letti = set(), set()             # per la PULIZIA
    for g, liv in sorted(scelte, key=lambda x: (x[0]["inizio"], x[0]["slug"])):
        html = scarica(g["url"])
        if html is None:
            log(f"  ERRORE: pagina dei risultati non leggibile: {g['nome']}")
            errori += 1
            continue
        incontri, grezze = leggi_incontri(html, g, liv)
        if grezze != len(incontri):
            controlli.append(f"{g['nome']}: righe nella pagina {grezze}, lette {len(incontri)}")
        slug_letti.add(g["slug"])
        tenuti, chiavi_gara = [], set()
        for i in incontri:
            if i["Categoria"] not in CATEGORIE_SENIOR:
                cat_scartate[i["Categoria"] or "(vuota)"] += 1
            elif i["Esito"] == "anomalo":
                anomali.append(i)
            elif i["Esito"] == "ok":
                uid_sul_sito.add(i["ID univoco"])
                # NOVITÀ 0.5: lo stesso incontro elencato due volte nella pagina (con due codici) si tiene una volta
                k = chiave_di(i)
                if k in chiavi_gara:
                    doppi_sito += 1
                    continue
                chiavi_gara.add(k)
                tenuti.append(i)
        nuovi = []
        for i in tenuti:
            if i["ID univoco"] in gia:
                continue
            if chiave_di(i) in gia_chiavi:       # NOVITÀ 0.5: stesso incontro già scritto con un altro codice
                doppi_notion += 1
                continue
            nuovi.append(i)
        per_livello[liv][0] += 1
        per_livello[liv][1] += len(tenuti)
        log(f"  {g['inizio']} {liv:<24} {g['nome'][:58]:<58} incontri {len(tenuti):>4} · nuovi {len(nuovi):>4}")

        # pagine dei singoli incontri: solo gare principali e solo incontri nuovi
        if DETTAGLI and liv in LIVELLI_DETTAGLIO:
            da_aprire = nuovi if not DRY_RUN else nuovi[:3]      # in prova solo un campione per gara
            for i in da_aprire:
                if minuti() > TEMPO_MAX_MINUTI:
                    break
                if completa_con_dettaglio(i):
                    dettagli_letti += 1
        uscita.extend(tenuti)

        if DRY_RUN:
            continue
        # NOVITÀ 0.6.3: il nome della gara deve esistere tra le opzioni di «Torneo»
        if nuovi and not assicura_opzione_torneo(g["nome"]):
            log(f"      Gara saltata (opzione «Torneo» mancante): {len(nuovi)} incontri non scritti.")
            errori += 1
            continue
        for n in nuovi:
            if minuti() > TEMPO_MAX_MINUTI:
                log(f"ATTENZIONE: fermo dopo {TEMPO_MAX_MINUTI:.0f} minuti; il prossimo lancio riprende da qui.")
                return chiudi(uscita, cat_scartate, anomali, controlli, per_livello, scritte,
                              errori + 1, dettagli_letti)
            try:
                # NOVITÀ 0.6: doppio controllo, nel caso la lettura iniziale di Notion fosse incompleta
                if VERIFICA and gia_in_notion(n):
                    doppi_verifica += 1
                    gia.add(n["ID univoco"])
                    gia_chiavi.add(chiave_di(n))
                    continue
                crea_riga(n)
                gia.add(n["ID univoco"])
                gia_chiavi.add(chiave_di(n))
                scritte += 1
                time.sleep(PAUSA_NOTION)
            except RuntimeError as e:
                log(f"      Errore su {n['Player 1']} vs {n['Player 2']}: {e}")
                errori += 1
    log(f"\nDoppioni evitati (NOVITÀ 0.5): incontri elencati due volte nella pagina del sito {doppi_sito} · "
        f"incontri già in Notion con un altro codice {doppi_notion}")
    if not DRY_RUN:
        log(f"Righe trovate già in Notion al doppio controllo (NOVITÀ 0.6): {doppi_verifica}"
            + ("" if VERIFICA else " (controllo spento: VERIFICA=false)"))
    if PULIZIA:
        _, _, err_pulizia = pulisci_doppioni(righe, uid_sul_sito, slug_letti)
        errori += err_pulizia
    return chiudi(uscita, cat_scartate, anomali, controlli, per_livello, scritte, errori, dettagli_letti)


def chiudi(uscita, cat_scartate, anomali, controlli, per_livello, scritte, errori, dettagli_letti):
    """CSV di controllo e riepilogo finale."""
    with open(CARTELLA / "prova_taekwondo.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=COLONNE_CSV, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(uscita)
    log("\n" + "=" * 78)
    log("RIEPILOGO")
    log("=" * 78)
    for liv, (ng, ni) in sorted(per_livello.items(), key=lambda x: -x[1][1]):
        log(f"  {liv:<26} gare {ng:>3}   incontri {ni:>6}")
    log(f"  {'TOTALE':<26} gare {sum(v[0] for v in per_livello.values()):>3}   incontri {len(uscita):>6}")
    log(f"  di cui nelle 8 categorie olimpiche: {sum(1 for i in uscita if i['Olimpica'] == 'sì')}")
    log("Turni: " + ", ".join(f"{k}={v}" for k, v in Counter(i["Codice turno"] for i in uscita).most_common()))
    log("Decisioni: " + ", ".join(f"{k}={v}" for k, v in Counter(i["Decisione"] for i in uscita).most_common()))
    log(f"  a tavolino ({', '.join(sorted(DECISIONI_A_TAVOLINO))}): "
        f"{sum(1 for i in uscita if i['Decisione'] in DECISIONI_A_TAVOLINO)} (scritti, l'ELO li escluderà)")
    log(f"ID univoci ripetuti: {len(uscita) - len({i['ID univoco'] for i in uscita})} (deve essere 0)")
    log(f"Pagine di dettaglio lette: {dettagli_letti}")
    log(f"Controllo righe nella pagina / righe lette: "
        f"{'tutto a posto' if not controlli else str(len(controlli)) + ' gare con differenze'}")
    for c in controlli:
        log(f"  · {c}")
    if anomali:
        log(f"Incontri anomali scartati (due vincitori o stesso atleta): {len(anomali)}")
        for i in anomali[:20]:
            log(f"  · {i['Torneo']} | {i['Categoria']} {i['Codice turno']} | {i['Player 1']} ({i['NOC 1']}) - "
                f"{i['Player 2']} ({i['NOC 2']}) {i['Decisione']}")
    if cat_scartate:
        log(f"Incontri scartati perché la categoria non è senior: {sum(cat_scartate.values())}")
        log("  " + ", ".join(f"{k}={v}" for k, v in sorted(cat_scartate.items())))
    ita = [i for i in uscita if i["Turno"] == "Finale" and "ITA" in (i["NOC 1"], i["NOC 2"])
           and i["Livello"] in LIVELLI_DETTAGLIO]
    log(f"\nControllo a campione · finali con italiani (gare principali): {len(ita)}")
    for i in ita[:15]:
        log(f"  {i['Torneo']} {i['Categoria']}: {i['Player 1']} ({i['NOC 1']}) b. {i['Player 2']} "
            f"({i['NOC 2']}) {i['Score']} {i['Round']}")
    log(f"\nRichieste al sito riuscite: {richieste['ok']} · pagine arrivate tagliate e riscaricate: "
        f"{richieste['incomplete']} · fallite: {richieste['errori']}")
    if _salvate:
        log(f"Pagine salvate per la diagnosi (cartella pagine/ negli Artifacts): {len(_salvate)}")
    if DRY_RUN:
        log("\nPROVA terminata: nessuna scrittura su Notion. File: prova_taekwondo.csv, rapporto_taekwondo.txt.")
    else:
        log(f"\nFatto. Righe scritte in Notion: {scritte}. Errori: {errori}. Minuti: {minuti():.0f}.")
    return 1 if errori or not uscita else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--da-file", help="pagina 'Match results' salvata da analizzare (collaudo senza rete)")
    args = ap.parse_args()
    log(f"Agente Taekwondo 0.6.3 · {'SOLO PROVA (non scrive su Notion)' if DRY_RUN else 'SCRITTURA su Notion'}"
        f" · {datetime.now():%d/%m/%Y %H:%M}")
    if args.da_file:
        finta = {"slug": "file", "nome": "file", "fine": None, "url": "file"}
        incontri, grezze = leggi_incontri(Path(args.da_file).read_text(encoding="utf-8"), finta, "prova")
        log(f"Righe nella pagina: {grezze} · lette: {len(incontri)}")
        for i in incontri[:20]:
            log(f"  {i['Codice turno']:<4} {i['Categoria']:<12} {i['Player 1']} ({i['NOC 1']}) b. "
                f"{i['Player 2']} ({i['NOC 2']}) {i['Score']} {i['Decisione']}")
        return 0
    return esegui()


if __name__ == "__main__":
    codice = 1
    try:
        codice = main()
    except SystemExit as e:
        codice = e.code if isinstance(e.code, int) else 1
        if not isinstance(e.code, int):
            log(str(e.code))
    except Exception:                       # qualsiasi errore finisce nel rapporto
        import traceback
        log(traceback.format_exc())
    finally:
        (CARTELLA / "rapporto_taekwondo.txt").write_text("\n".join(_righe_log) + "\n", encoding="utf-8")
    sys.exit(codice)
