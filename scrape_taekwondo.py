"""Agente Taekwondo risultati - versione 0.1 (SOLO PROVA, sessione 1)

Legge dal sito ufficiale dei risultati di World Taekwondo
    https://results.worldtaekwondo.org/competitions
(è il sito che la pagina "RECORD & STATS" di worldtaekwondo.org mostra dentro un riquadro)
tutti gli incontri delle gare dal 1/1/2025 in poi e prepara un rapporto.

In questa versione NON scrive nulla su Notion: serve solo a verificare
- che il sito risponda ai server di GitHub (il sito del ranking, simplycompete, li blocca);
- quante gare e quanti incontri ci sono, divisi per livello;
- quali turni e quali tipi di decisione (PTF, WDR, DSQ, ...) compaiono.

File prodotti:
    rapporto_taekwondo.txt   riepilogo leggibile
    prova_taekwondo.csv      tutti gli incontri trovati (punto e virgola, si apre con Excel)

Variabili (tutte facoltative):
    DATA_INIZIO   prima data da leggere, formato AAAA-MM-GG (predefinita 2025-01-01)
    SOLO_GARA     legge solo le gare il cui indirizzo contiene questo testo (per le prove)
    DETTAGLI      quanti incontri aprire nella pagina di dettaglio, come campione (predefinito 20)
"""
import csv
import os
import re
import sys
import time
from collections import Counter, defaultdict
from datetime import date, datetime

import requests
from bs4 import BeautifulSoup

# ------------------------------------------------------------------ impostazioni
SITO = "https://results.worldtaekwondo.org"
DATA_INIZIO = os.getenv("DATA_INIZIO", "2025-01-01").strip() or "2025-01-01"
SOLO_GARA = os.getenv("SOLO_GARA", "").strip().lower()
DETTAGLI = int(os.getenv("DETTAGLI", "20") or 0)
PAUSA = 1.0                     # secondi di pausa tra una richiesta e l'altra (cortesia verso il sito)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/130.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en",
}

# Tipo di gara come lo scrive il sito (classe "grp-..." della riga nell'elenco)
TIPI_SITO = {"og": "Giochi Olimpici", "wc": "Campionati del Mondo", "gp": "Grand Prix",
             "gpc": "Grand Prix Challenge", "gs": "Grand Slam", "rec": "Riconosciuta"}

# Gare da scartare sempre: non sono senior "kyorugi" (combattimento)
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

# Nomi dei turni (stessa convenzione dell'agente scherma, scheda 10 §5.5)
TURNI = {"F": "Finale", "SF": "Semifinale", "QF": "Quarti di finale",
         "BMC": "Finale 3° posto", "BRZ": "Finale 3° posto"}

# Categorie olimpiche (LA28 usa le stesse 8 di Parigi 2024)
OLIMPICHE = {"Men -58kg", "Men -68kg", "Men -80kg", "Men +80kg",
             "Women -49kg", "Women -57kg", "Women -67kg", "Women +67kg"}

# Categorie senior di World Taekwondo: le 16 dei Mondiali più le 2 olimpiche più pesanti.
# Alcuni Open (es. China Open 2025) mettono nella stessa gara anche cadetti e junior
# ("Boys", "Girls", "Men -48kg"...): quegli incontri vengono scartati e contati nel rapporto.
# Attenzione: -63 kg e -68 kg uomini esistono anche tra i junior [DA VERIFICARE nelle gare miste].
CATEGORIE_SENIOR = OLIMPICHE | {
    "Men -54kg", "Men -63kg", "Men -74kg", "Men -87kg", "Men +87kg",
    "Women -46kg", "Women -53kg", "Women -62kg", "Women -73kg", "Women +73kg"}

# Decisioni: PTF = punti, RSC = l'arbitro ferma l'incontro, PTG = distacco di punti,
# SUP = superiorità, WDR = ritiro, DSQ/DQB = squalifica. Le ultime tre sono "a tavolino"
# [DA DECIDERE] se scriverle in Notion e se usarle nell'ELO (nel judo NO, regola 14 del README).
DECISIONI_A_TAVOLINO = {"WDR", "DSQ", "DQB"}

MESI = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


# ------------------------------------------------------------------ lettura del sito
sessione = requests.Session()
sessione.headers.update(HEADERS)
richieste = {"ok": 0, "errori": 0}


def scarica(url):
    """Scarica una pagina; fino a 3 tentativi con pausa crescente. Restituisce il testo o None."""
    for tentativo in range(3):
        try:
            r = sessione.get(url, timeout=40)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            richieste["ok"] += 1
            return r.text
        except requests.RequestException as e:
            if tentativo == 2:
                richieste["errori"] += 1
                print(f"  ERRORE su {url}: {e}")
                return None
            time.sleep(3 + tentativo * 3)
        finally:
            time.sleep(PAUSA)


def leggi_date(testo):
    """Trasforma '28 - 29 Nov 2026', '27 Nov 2026', '30 Nov - 2 Dec 2026' in (inizio, fine)."""
    t = re.sub(r"\s+", " ", testo).strip()
    anno = re.search(r"(\d{4})\s*$", t)
    if not anno:
        return None, None
    anno = int(anno.group(1))
    pezzi = re.findall(r"(\d{1,2})(?:\s+([A-Za-z]{3}))?", t[:t.rfind(str(anno))])
    giorni = [(int(g), MESI.get(m.lower()) if m else None) for g, m in pezzi]
    if not giorni:
        return None, None
    mese_fine = next((m for _, m in reversed(giorni) if m), None)
    g1, m1 = giorni[0]
    g2, m2 = giorni[-1]
    m1 = m1 or mese_fine
    m2 = m2 or mese_fine
    try:
        inizio = date(anno, m1, g1)
        fine = date(anno, m2, g2)
    except (TypeError, ValueError):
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


def elenco_gare():
    """Tutte le gare dell'elenco del sito, con date, tipo e link ai risultati."""
    html = scarica(f"{SITO}/competitions")
    if html is None:
        sys.exit("ERRORE: l'elenco delle gare non è leggibile: il sito non risponde.")
    soup = BeautifulSoup(html, "html.parser")
    gare = []
    for riga in soup.select("tr[class*='grp-']"):
        tipo = next((c[4:] for c in riga.get("class", []) if c.startswith("grp-")), "")
        celle = riga.find_all("td")
        if not celle:
            continue
        img = riga.find("img")
        nome = (img.get("alt") if img else "") or ""
        if not nome:
            nome = re.sub(r"\s+", " ", celle[2].get_text(" ")).strip() if len(celle) > 2 else ""
        inizio, fine = leggi_date(celle[0].get_text(" "))
        link = next((a["href"] for a in riga.find_all("a", href=True)
                     if re.search(r"/competitions/[^/]+/results$", a["href"])), None)
        live = next((a["href"] for a in riga.find_all("a", href=True)
                     if a["href"].endswith("/live")), None)
        gare.append({"tipo": tipo, "nome": nome.strip(), "inizio": inizio, "fine": fine,
                     "url": link, "live": live,
                     "slug": (link or live or "").rstrip("/").split("/")[-2] if (link or live) else ""})
    return gare


def testo(cella):
    return re.sub(r"\s+", " ", cella.get_text(" ")).strip()


def leggi_incontri(gara, livello):
    """Legge la pagina 'Match results' di una gara: un elemento per incontro."""
    html = scarica(gara["url"])
    if html is None:
        return [], "pagina dei risultati non leggibile"
    # Nel codice del sito, dopo la bandiera del primo atleta, c'è un "</div>" di troppo:
    # i browser lo ignorano, ma il lettore di Python chiuderebbe la riga a metà. Lo tolgo.
    html = re.sub(r"(<span>[^<]{2,4}</span>)\s*</div>", r"\1", html)
    soup = BeautifulSoup(html, "html.parser")
    incontri, turno, categoria = [], "", ""
    for riga in soup.select("tr.rowlink"):
        c = riga.find_all("td")
        if len(c) < 8:
            continue
        # turno e categoria sono scritti solo sulla prima riga di ogni gruppo: li "trascino" sotto
        turno = testo(c[0]) or turno
        categoria = testo(c[1]) or categoria
        noc_a, nome_a, nome_b, noc_b = testo(c[2]), testo(c[3]), testo(c[6]), testo(c[7])
        vince_a = "winner" in (c[3].get("class") or [])
        vince_b = "winner" in (c[6].get("class") or [])
        numeri = [testo(s) for s in c[4].find_all("span")]
        if len(numeri) < 2:
            numeri = (re.findall(r"\d+", testo(c[4])) + ["", ""])[:2]
        decisione = testo(c[5])
        uuid = re.search(r"/results/([0-9a-f-]{36})", riga.get("onclick", ""))
        uuid = uuid.group(1) if uuid else ""
        if not (vince_a or vince_b):
            esito = "senza vincitore"
        elif (vince_a and vince_b) or nome_a == nome_b:
            esito = "anomalo"          # es. Bangkok 2025: stesso atleta da tutte e due le parti
        else:
            esito = "ok"
        # il vincitore va sempre come Player 1 (come nella scherma)
        if vince_b and not vince_a:
            p1, n1, p2, n2, s1, s2 = nome_b, noc_b, nome_a, noc_a, numeri[1], numeri[0]
        else:
            p1, n1, p2, n2, s1, s2 = nome_a, noc_a, nome_b, noc_b, numeri[0], numeri[1]
        genere = "Men" if categoria.startswith("Men") else "Women" if categoria.startswith("Women") else ""
        dim = re.fullmatch(r"R(\d+)", turno)
        incontri.append({
            "id": f"{gara['slug']}|{uuid}",
            "torneo": gara["nome"], "livello": livello,
            "data_inizio": gara["inizio"].isoformat() if gara["inizio"] else "",
            "data_fine": gara["fine"].isoformat() if gara["fine"] else "",
            "categoria": categoria, "olimpica": "sì" if categoria in OLIMPICHE else "no",
            "gender": genere, "codice_turno": turno,
            "turno": TURNI.get(turno) or (f"Tabellone da {dim.group(1)}" if dim else turno),
            "player1": p1, "noc1": n1, "player2": p2, "noc2": n2,
            "score": f"{s1}-{s2}", "decisione": decisione, "esito": esito,
            "fonte": f"{gara['url']}/{uuid}" if uuid else gara["url"],
        })
    return incontri, ""


def leggi_dettaglio(url):
    """Pagina di un incontro: punti di ogni round e codici profilo WT dei due atleti."""
    html = scarica(url)
    if html is None:
        return None
    soup = BeautifulSoup(html, "html.parser")
    rounds = [" ".join(testo(td) for td in tr.find_all("td"))
              for tr in soup.select("tr.match-detail-round-score")]
    profili = [a["href"].rstrip("/").split("/")[-1] for a in soup.select("a.btn-profile[href]")]
    titolo = soup.select_one("h2.table-title")
    return {"titolo": testo(titolo) if titolo else "", "rounds": rounds, "profili": profili}


# ------------------------------------------------------------------ programma principale
def main():
    limite = datetime.strptime(DATA_INIZIO, "%Y-%m-%d").date()
    oggi = date.today()
    righe_rapporto = []

    def scrivi(r=""):
        print(r)
        righe_rapporto.append(r)

    scrivi(f"Agente Taekwondo 0.1 - SOLO PROVA - {datetime.now():%d/%m/%Y %H:%M}")
    scrivi(f"Fonte: {SITO}/competitions - gare dal {limite:%d/%m/%Y}")
    gare = elenco_gare()
    scrivi(f"Gare nell'elenco del sito (tutti gli anni): {len(gare)}")

    scelte, scartate = [], Counter()
    for g in gare:
        if not g["inizio"] or g["inizio"] < limite:
            continue
        if SOLO_GARA and SOLO_GARA not in (g["slug"] + g["nome"]).lower():
            continue
        liv = livello_di(g["tipo"], g["nome"])
        if liv is None:
            scartate["non senior / non combattimento"] += 1
            continue
        if not g["url"]:
            scartate["senza pagina dei risultati (in corso o mai pubblicata)"] += 1
            scrivi(f"  · senza risultati: {g['nome']} ({g['inizio']})")
            continue
        if g["inizio"] > oggi:
            scartate["futura"] += 1
            continue
        scelte.append((g, liv))
    scrivi(f"Gare da leggere: {len(scelte)}   Scartate: {dict(scartate)}")
    scrivi()

    tutti, per_livello, problemi = [], defaultdict(lambda: [0, 0]), []
    cat_scartate = Counter()
    for g, liv in sorted(scelte, key=lambda x: x[0]["inizio"]):
        incontri, errore = leggi_incontri(g, liv)
        if errore:
            problemi.append(f"{g['nome']}: {errore}")
        for i in incontri:
            if i["categoria"] not in CATEGORIE_SENIOR:
                cat_scartate[i["categoria"]] += 1
        incontri = [i for i in incontri if i["categoria"] in CATEGORIE_SENIOR]
        per_livello[liv][0] += 1
        per_livello[liv][1] += len(incontri)
        cat = {i["categoria"] for i in incontri}
        print(f"  {g['inizio']} {liv:<24} {g['nome'][:60]:<60} incontri {len(incontri):>4}  categorie {len(cat)}")
        tutti.extend(incontri)

    # ---- riepiloghi
    scrivi("=== Gare e incontri per livello ===")
    for liv, (ng, ni) in sorted(per_livello.items(), key=lambda x: -x[1][1]):
        scrivi(f"  {liv:<26} gare {ng:>3}   incontri {ni:>6}")
    scrivi(f"  {'TOTALE':<26} gare {sum(v[0] for v in per_livello.values()):>3}   incontri {len(tutti):>6}")
    olimp = sum(1 for i in tutti if i["olimpica"] == "sì")
    scrivi(f"  di cui nelle 8 categorie olimpiche: {olimp}")
    scrivi()
    scrivi("=== Turni (codice del sito) ===")
    scrivi("  " + ", ".join(f"{k}={v}" for k, v in Counter(i["codice_turno"] for i in tutti).most_common()))
    scrivi("=== Decisioni ===")
    scrivi("  " + ", ".join(f"{k}={v}" for k, v in Counter(i["decisione"] for i in tutti).most_common()))
    scrivi(f"  a tavolino ({', '.join(sorted(DECISIONI_A_TAVOLINO))}): "
           f"{sum(1 for i in tutti if i['decisione'] in DECISIONI_A_TAVOLINO)}")
    scrivi(f"  senza vincitore: {sum(1 for i in tutti if i['esito'] == 'senza vincitore')}")
    anomali = [i for i in tutti if i["esito"] == "anomalo"]
    scrivi(f"  anomali (due vincitori o stesso atleta): {len(anomali)}")
    for i in anomali[:20]:
        scrivi(f"    {i['torneo']} | {i['categoria']} {i['codice_turno']} | "
               f"{i['player1']} ({i['noc1']}) - {i['player2']} ({i['noc2']}) {i['decisione']}")
    ids = Counter(i["id"] for i in tutti)
    scrivi(f"=== ID univoci ripetuti: {sum(1 for v in ids.values() if v > 1)} ===")
    nomi_cat = Counter(i["categoria"] for i in tutti)
    scrivi("=== Categorie (nome del sito) ===")
    scrivi("  " + ", ".join(f"{k}={v}" for k, v in sorted(nomi_cat.items())))
    if cat_scartate:
        scrivi(f"=== Incontri scartati perché la categoria non è senior: {sum(cat_scartate.values())} ===")
        scrivi("  " + ", ".join(f"{k or '(vuota)'}={v}" for k, v in sorted(cat_scartate.items())))
    if problemi:
        scrivi("=== Problemi ===")
        for p in problemi:
            scrivi("  " + p)

    # ---- campione di pagine di dettaglio (punti dei round e codice profilo WT)
    if DETTAGLI and tutti:
        scrivi()
        scrivi(f"=== Campione di {DETTAGLI} pagine di dettaglio ===")
        passo = max(1, len(tutti) // DETTAGLI)
        for i in tutti[::passo][:DETTAGLI]:
            d = leggi_dettaglio(i["fonte"])
            if d:
                scrivi(f"  {i['player1']} - {i['player2']} {i['score']} {i['decisione']} | "
                       f"{d['titolo']} | round: {' ; '.join(d['rounds'])} | profili: {' '.join(d['profili'])}")

    scrivi()
    scrivi(f"Richieste al sito riuscite: {richieste['ok']}, fallite: {richieste['errori']}")

    with open("prova_taekwondo.csv", "w", newline="", encoding="utf-8-sig") as f:
        if tutti:
            w = csv.DictWriter(f, fieldnames=list(tutti[0].keys()), delimiter=";")
            w.writeheader()
            w.writerows(tutti)
    with open("rapporto_taekwondo.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(righe_rapporto) + "\n")
    print("\nScritti rapporto_taekwondo.txt e prova_taekwondo.csv (nessuna scrittura su Notion).")
    if richieste["ok"] == 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
