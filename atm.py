"""Un processo per sportello. Eseguire atm.py con un numero da 1 a 4."""

import argparse
from datetime import datetime
import json
import socket
import time

HOST = "127.0.0.1"
BASE = 51000
SALDO_INIZIALE = 1000
# Secondi per rendere leggibili il viaggio del messaggio e la sezione critica.
TRANSITO = 1.6
DURATA_OPERAZIONE = 1.5


def configurazione():
    parser = argparse.ArgumentParser(description="Sportello bancario Token Ring")
    parser.add_argument("nodo", type=int, choices=range(1, 5))
    gruppo = parser.add_mutually_exclusive_group()
    gruppo.add_argument("--prelievo", type=int, metavar="EURO")
    gruppo.add_argument("--deposito", type=int, metavar="EURO")
    gruppo.add_argument("--passa", action="store_true", help="nessuna richiesta")
    args = parser.parse_args()

    # Una sola richiesta locale, indipendente dal saldo che arrivera' nel token.
    if args.passa:
        richiesta = None
    elif args.prelievo is not None:
        richiesta = ("prelievo", args.prelievo)
    elif args.deposito is not None:
        richiesta = ("deposito", args.deposito)
    else:
        richiesta = {2: ("prelievo", 200), 3: ("deposito", 100),
                     4: ("prelievo", 500)}.get(args.nodo)
    return args.nodo, richiesta


def log(nodo, testo):
    ora = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"{ora} [ATM{nodo}] {testo}", flush=True)


def transazione(nodo, token, richiesta):
    """Solo il possessore del token puo' entrare in questa funzione."""
    tipo, importo = richiesta
    saldo = token["saldo"]
    log(nodo, f"INIZIO {tipo} {importo} EUR | saldo {saldo}")
    # L'attesa evidenzia la sezione critica. Il token resta qui fino a FINE.
    time.sleep(DURATA_OPERAZIONE)
    if importo <= 0:
        esito = "RIFIUTO: importo non positivo"
    elif tipo == "prelievo" and importo > saldo:
        esito = "RIFIUTO: fondi insufficienti"
    else:
        saldo += importo if tipo == "deposito" else -importo
        token["saldo"] = saldo
        esito = "OK"
    log(nodo, f"FINE {esito} | saldo {saldo} EUR")


def inoltra(nodo, successore, token):
    # Un collegamento TCP trasporta un solo messaggio JSON. La chiusura
    # delimita il messaggio anche se i byte arrivano in piu' frammenti.
    token["passo"] += 1
    dati = json.dumps(token).encode("utf-8")
    with socket.create_connection((HOST, BASE + successore), timeout=5) as conn:
        log(nodo, f"INVIO #{token['passo']} ad ATM{successore} | saldo {token['saldo']}")
        conn.sendall(dati)


def ricevi(server):
    # Su Windows un'attesa illimitata in accept() puo' bloccare Ctrl+C.
    # Ogni pausa restituisce il controllo a Python senza creare nuovi token.
    while True:
        try:
            conn, _ = server.accept()
            break
        except socket.timeout:
            continue
    with conn:
        conn.settimeout(5)
        with conn.makefile("r", encoding="utf-8") as flusso:
            messaggio = flusso.read()
    # Simulazione della latenza del canale, prima della consegna al nodo.
    time.sleep(TRANSITO)
    return json.loads(messaggio)


def esegui(nodo, richiesta):
    # Ogni sportello calcola un solo destinatario. Dopo ATM4 si torna ad ATM1.
    successore = nodo % 4 + 1
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, BASE + nodo))
        server.listen()
        server.settimeout(0.25)
        log(nodo, f"Ascolto {HOST}:{BASE + nodo} | verso ATM{successore}")
        azione = f"{richiesta[0]} {richiesta[1]} EUR" if richiesta else "nessuna"
        log(nodo, f"Richiesta: {azione}")

        # Unico punto di creazione, fuori dal ciclo. Mai rigenerare il token
        # in caso di errore: si rischierebbero due accessi simultanei.
        if nodo == 1:
            input("Quando gli altri tre ATM sono pronti, premi INVIO.\n")
            token = {"saldo": SALDO_INIZIALE, "passo": 0}
            log(nodo, f"CREAZIONE token | saldo {SALDO_INIZIALE} EUR")
        else:
            token = ricevi(server)

        while True:
            if token["passo"]:
                log(nodo, f"RICEVO #{token['passo']} | saldo {token['saldo']} EUR")
            if richiesta is not None:
                transazione(nodo, token, richiesta)
                richiesta = None  # I giri successivi non ripetono l'operazione.
            # Senza richieste il nodo inoltra subito. Dopo l'invio deve
            # attendere un nuovo messaggio prima di poter agire di nuovo.
            inoltra(nodo, successore, token)
            del token
            token = ricevi(server)


if __name__ == "__main__":
    numero, operazione = configurazione()
    try:
        esegui(numero, operazione)
    except KeyboardInterrupt:
        print()
        log(numero, "Arresto manuale")
    except (OSError, ValueError, EOFError) as errore:
        log(numero, f"Errore: {errore}")
        log(numero, "Controlla porte e nodi. Riavvia tutti e quattro gli ATM.")
        raise SystemExit(1)
