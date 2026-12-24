# GameStick su Windows · Ripristinare la levetta destra

[English](README.md) · [Misure e dettagli USB](INVESTIGATION.md)

Se muovendo la levetta destra si accendono i pulsanti 1, 2, 3 e 4 in `joy.cpl`, il problema può dipendere dal profilo USB del ricevitore. Sul kit provato, due pad wireless con un unico ricevitore, siamo riusciti a muovere il personaggio e orientare la visuale con comandi indipendenti.

La procedura originale ha funzionato su un PC Windows 11. Questa versione sperimentale cerca automaticamente la porta e le interfacce. Abbiamo verificato il rilevamento dei dati memorizzati da Windows e i test simulati. Resta da ripetere sul ricevitore l’intera procedura con la versione portabile.

## Procedura

1. Installa [Python per Windows](https://www.python.org/downloads/windows/) dalla versione 3.10 in poi. Abilita il comando `python` o `py`. Non servono pacchetti aggiuntivi.
2. Su GitHub scegli **Code → Download ZIP** ed estrai la cartella intera. Chiudi il gioco e gli eventuali programmi che creano pad virtuali.
3. Collega normalmente un solo ricevitore, accendi entrambi i controller e attendi qualche secondo.
4. Fai doppio clic su **`Activate.cmd`** senza privilegi di amministratore. Se il programma conferma che `20BC:5500` è già attivo con entrambe le interfacce, lascia tutto collegato.
5. Quando leggi **Unplug ONLY the gamepad receiver**, stacca solo il ricevitore dei pad per quattro secondi e reinseriscilo nella **stessa porta USB**. Tieni aperta la finestra. Non occorre premere MODE o SELECT.
6. Attendi **20BC:5500 detected**. Se prima compare `Windows error 31`, lascia proseguire il programma. Durante le nostre prove la lettura ha restituito quell’errore anche quando il ricevitore è passato al profilo desiderato.
7. Premi **Win + R**, digita `joy.cpl` e apri **Proprietà → Test** per ciascun controller. Gira le due levette prima separatamente e poi insieme. Sul nostro kit la sinistra muoveva X/Y e la destra Z/Rz. I quattro pulsanti frontali restavano indipendenti.
8. Avvia Steam e il gioco. Steam riconosceva i due pad come **Betop BFM Gamepad**. Abbiamo cercato questa soluzione per *Outward*. Se le levette funzionano in Windows ma il gioco non risponde, verifica la configurazione di Steam Input per quel titolo.

Puoi chiudere il programma dopo l’attivazione. Se scolleghi il ricevitore, al collegamento successivo potrebbe tornare il profilo iniziale. In quel caso ripeti la procedura.

## Se non funziona

Il nostro ricevitore compariva per circa un quarto di secondo come `2563:0555` e di solito passava a `0810:0001`. La scritta Twin USB Joystick da sola non identifica un modello compatibile.

- **No matching startup pair** indica che mancano le due interfacce di avvio attese. Ricollega il ricevitore normalmente, attendi e riapri il programma sulla stessa porta.
- **20BC:5500 not detected** indica che il cambio non è stato rilevato. Riprova una volta con il programma già in attesa. Se fallisce ancora, evita cicli continui di riavvio.
- Per controllare i profili senza interrogare i pad, esegui `python -I -S gamestick.py --check` dalla cartella estratta. Windows conserva le informazioni delle porte anche dopo lo scollegamento.

Non occorre modificare driver, formattare chiavette o installare Linux. Per segnalare un problema bastano modello, versioni di Windows e Python, codici VID/PID e comportamento dei due pad. Evita di pubblicare percorsi completi, numeri di serie e registri USB.
