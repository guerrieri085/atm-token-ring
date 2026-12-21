# Transazioni bancarie con Token Ring

Quattro sportelli simulati su localhost operano su un conto da 1.000 euro. Il token è un messaggio JSON che contiene il saldo in euro interi e il numero del passaggio. Viaggia via TCP da ATM1 ad ATM2, ATM3, ATM4 e di nuovo ad ATM1. Solo chi lo riceve può modificare il saldo.

[Video dei quattro terminali](dimostrazione.mp4) · Se GitHub non mostra il lettore, scaricare il file MP4.

Il filmato affianca le catture simultanee delle quattro console di Windows. Le finestre mostrano i log originali di `atm.py`. Il programma di registrazione avvia i processi, invia una riga vuota ad ATM1 e infine il segnale Ctrl+C a ciascuna console. Per ripetere la prova a mano bastano i comandi qui sotto.

## Istruzioni di Esecuzione

È sufficiente Python 3 (prova effettuata con Python 3.14.0 su Windows). Non servono compilazione o pacchetti esterni. Aprire quattro terminali nella cartella che contiene `atm.py` ed eseguire un comando in ciascuno, nell'ordine indicato.

| Terminale | Comando Windows | Porta TCP | Richiesta |
| --- | --- | --- | --- |
| 2 | `py -3 atm.py 2` | 51002 | Prelievo di 200 euro |
| 3 | `py -3 atm.py 3` | 51003 | Deposito di 100 euro |
| 4 | `py -3 atm.py 4` | 51004 | Prelievo di 500 euro |
| 1 | `py -3 atm.py 1` | 51001 | Nessuna |

Se serve, sostituire `py -3` con `python` o `python3` secondo il comando associato a Python 3 sul proprio sistema. L'indirizzo è sempre `127.0.0.1`.

Quando tutti i nodi mostrano `Ascolto`, premere di nuovo Invio solo in ATM1. Il saldo passa da 1.000 a 800, poi a 900 e infine a 400 euro. Il numero dopo # collega l'invio in un terminale alla ricezione nel successivo. Ogni INIZIO deve avere la sua FINE prima del passaggio del token. Le richieste vengono consumate una sola volta. Al giro successivo il saldo resta a 400 euro.

Per fermare la simulazione premere Ctrl+C in ciascun terminale. Anche mentre attende una connessione, ogni ATM torna a controllare le interruzioni ogni 0,25 secondi. Questo intervallo non indica un guasto e non provoca la creazione di un nuovo token.

Se un nodo si arresta, l'anello si interrompe. Fermare le altre istanze e ripartire con quattro terminali. Ogni nuova esecuzione riparte da 1.000 euro. Il saldo non viene salvato su disco.

## Altre prove

A ogni avvio si può cambiare la richiesta di un singolo sportello con una delle opzioni `--deposito N`, `--prelievo N` o `--passa`. Gli importi sono espressi in euro interi. Per esempio, sostituire solo il comando di ATM2 con `py -3 atm.py 2 --prelievo 1200`. ATM2 rifiuta l'operazione, ATM3 porta il saldo a 1.100 euro e ATM4 lo riduce a 600. Anche un importo nullo o negativo viene rifiutato.
