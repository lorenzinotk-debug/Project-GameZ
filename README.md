# Project GameZ: La Tua Classifica Videogames della Community!

Benvenuto in **Project GameZ**, una piattaforma web interattiva dove gli appassionati di videogiochi possono scoprire, votare, recensire e gestire le proprie classifiche personalizzate. Il progetto integra dati da un'API esterna per arricchire l'esperienza di ricerca e aggiunta di nuovi titoli, il tutto gestito da una community dinamica.

---

## Caratteristiche Principali

*   **Autenticazione Utente:** Registrazione, accesso e logout sicuri per ogni membro della community.
*   **Gestione Giochi:** Gli utenti loggati possono aggiungere nuovi giochi al catalogo. È possibile modificare o rimuovere solo i giochi che si sono personalmente creati.
*   **Recensioni e Voti:** Esprimi il tuo giudizio sui giochi con un voto da 1 a 10 e, se lo desideri, lascia una recensione testuale dettagliata. È possibile aggiornare il proprio voto in qualsiasi momento.
*   **Classifica Globale:** Visualizza tutti i giochi del catalogo ordinati per voto medio e numero di recensioni. I primi tre giochi in classifica vengono evidenziati con badge speciali per il 1°, 2° e 3° posto.
*   **Ricerca Avanzata (API IGDB):** Cerca giochi dettagliati tramite un'integrazione con l'API IGDB (Internet Game Database), completa di paginazione dei risultati (20 giochi per pagina).
*   **Autocomplete Intelligente (Versione JavaScript-Free):** Durante l'aggiunta di un gioco, puoi digitare il titolo e poi cliccare un bottone per richiedere suggerimenti (fino a 20 risultati) dall'API IGDB per pre-compilare i campi Titolo, Genere e URL Immagine. Un comodo link "Se non trovi il tuo gioco, cercalo qui!" ti indirizza alla pagina di ricerca completa.
*   **Dashboard Personalizzata ("I Miei Giochi"):** Una sezione dedicata dove puoi vedere i titoli che hai aggiunto e le recensioni/voti che hai espresso, con pulsanti per modificare o eliminare i tuoi giochi.
*   **Design Responsive:** Un'interfaccia utente pulita, moderna e adattiva, ottimizzata per una navigazione fluida su diversi dispositivi (desktop, tablet, mobile).
*   **Navbar Adattiva:** La barra di navigazione principale adatta l'ordine dei link e mostra informazioni di benvenuto personalizzate a seconda che l'utente sia loggato o meno.
*   **Messaggio di Benvenuto Personalizzato:** Nella home page, il messaggio di benvenuto per gli utenti loggati è evidenziato con un'icona e l'username in risalto.

---

## Stack Tecnologico

Il progetto è realizzato con le seguenti tecnologie:

*   **Backend:** Python 3.x, Django 5.x
*   **Frontend:** HTML5, CSS3, ( JavaScript personalizzato per l'autocomplete)
*   **Database:** SQLite (di default per lo sviluppo)
*   **API Esterne:** IGDB (tramite Twitch OAuth)
*   **Gestione Ambiente:** Anaconda / Miniconda (fortemente raccomandato per isolare le dipendenze)

---

## Descrizione Dettagliata del Database

Il database di **Project GameZ** è il cuore pulsante dell'applicazione, gestendo tutte le informazioni relative a giochi, utenti e interazioni. Il progetto utilizza **SQLite** (`db.sqlite3`) come database di default per lo sviluppo, grazie alla sua facilità d'uso e configurazione zero. La sua struttura è interamente definita tramite i modelli Django presenti in `games/models.py`.

### 1. Modello `User` (Utenti - integrato da Django)

Sebbene non definito direttamente in `games/models.py`, il progetto si appoggia al modello `User` predefinito di Django (`django.contrib.auth.models.User`). Questo modello gestisce le informazioni base degli utenti che interagiscono con la piattaforma, come:

*   **`id`:** Chiave primaria unica per ogni utente.
*   **`username`:** Nome utente unico per il login.
*   **`email`:** Indirizzo email dell'utente (aggiunto tramite `RegistrazioneForm`).
*   **`password`:** Password (hashata per sicurezza).
*   **`first_name`, `last_name`:** Nome e cognome (opzionali).
*   **`is_active`, `is_staff`, `is_superuser`:** Flag per lo stato dell'account e i permessi.
*   **`date_joined`:** Data di registrazione.
*   **`last_login`:** Ultimo accesso.

### 2. Modello `Game` (Giochi)

Questo è il modello centrale che rappresenta ogni videogioco presente nel catalogo.

*   **Tabelle e Campi:**
    *   **`id` (int):** Chiave primaria autoincrementante.
    *   **`title` (stringa, max 200 caratteri):** Il titolo del gioco. È `unique=True`, il che significa che non possono esistere due giochi con lo stesso titolo nel database.
    *   **`genre` (stringa, max 100 caratteri):** Il genere del gioco (es. "Azione", "RPG", "Strategia").
    *   **`description` (testo lungo):** Una descrizione estesa del gioco (`blank=True`, quindi può essere vuota).
    *   **`image_url` (URL, max 500 caratteri):** Un URL a un'immagine di copertina del gioco (`blank=True, null=True`, quindi opzionale).
    *   **`user` (ForeignKey all'utente):** Collega il gioco all'utente che lo ha aggiunto. Se l'utente viene eliminato, questo campo viene impostato a `NULL` (`on_delete=models.SET_NULL`), preservando il gioco ma dissociandolo dall'autore.
    *   **`created_at` (Data/Ora):** La data e l'ora esatte in cui il gioco è stato aggiunto (`auto_now_add=True`, impostato automaticamente alla creazione).
*   **Funzionalità Aggiuntive (Properties Python):**
    *   **`average_rating`:** Una proprietà calcolata dinamicamente che restituisce la media di tutti i voti (da 1 a 10) che il gioco ha ricevuto. Se non ci sono voti, restituisce `0.0`. Viene arrotondato a un decimale.
        *(Implementazione in `models.py`: `self.reviews.aggregate(Avg('rating'))`)*
    *   **`review_count`:** Una proprietà calcolata che restituisce il numero totale di recensioni/voti che il gioco ha ricevuto.
        *(Implementazione in `models.py`: `self.reviews.count()`)*
*   **Comportamento:**
    *   Ordinato alfabeticamente per titolo (`ordering = ['title']`).
    *   `verbose_name` e `verbose_name_plural` per una migliore leggibilità nel pannello di amministrazione (`Gioco`, `Giochi`).

### 3. Modello `GameReview` (Recensioni e Voti)

Questo modello memorizza ogni singolo voto e recensione lasciata da un utente per un gioco.

*   **Tabelle e Campi:**
    *   **`id` (int):** Chiave primaria autoincrementante.
    *   **`game` (ForeignKey al gioco):** Collega la recensione al gioco recensito. Se il gioco viene eliminato, tutte le recensioni ad esso associate vengono eliminate automaticamente (`on_delete=models.CASCADE`). Questo crea anche un `related_name='reviews'` che permette di accedere a tutte le recensioni di un gioco tramite `game_instance.reviews.all()`.
    *   **`user` (ForeignKey all'utente):** Collega la recensione all'utente che l'ha lasciata. Se l'utente viene eliminato, anche le sue recensioni vengono eliminate (`on_delete=models.CASCADE`).
    *   **`rating` (intero):** Il voto assegnato dall'utente al gioco. È un campo obbligatorio e ha dei validatori che assicurano che il valore sia compreso tra 1 e 10 (`MinValueValidator(1), MaxValueValidator(10)`).
    *   **`comment` (testo lungo):** La recensione testuale dell'utente (`blank=True`, quindi può essere vuota).
    *   **`created_at` (Data/Ora):** La data e l'ora esatte in cui la recensione è stata creata (`auto_now_add=True`).
*   **Funzionalità/Constraint:**
    *   **Unicità della Recensione:** La combinazione `('user', 'game')` è `unique_together`. Ciò garantisce che un utente possa lasciare **una sola recensione e un solo voto per ogni gioco**, evitando duplicati. Se tenta di aggiungerne un'altra, quella esistente verrà aggiornata.
    *   **Ordinamento:** Le recensioni sono ordinate dalla più recente alla meno recente (`ordering = ['-created_at']`).
*   **Comportamento:**
    *   `verbose_name` e `verbose_name_plural` per una migliore leggibilità nel pannello di amministrazione (`Recensione/Voto Gioco`, `Recensioni/Voti Giochi`).

### Relazioni tra i Modelli (Schema Semplificato)

*   **`User` (Utente) ─┐**
*   **`Game` (Gioco)   ├─── `GameReview` (Recensione/Voto)**
*   **`User` (Utente) ─┘**
*   **`Game` (Gioco) <── `User` (Creatore del gioco)**

In pratica:
*   Un `User` può aggiungere molti `Game`.
*   Un `Game` può essere recensito da molti `User`.
*   Un `User` può lasciare recensioni per molti `Game`.
*   Ogni `GameReview` è collegata a *un solo* `Game` e a *un solo* `User`.

### Gestione e Evoluzione del Database con Django Migrations

Il database è gestito tramite il potente sistema di migrazioni di Django. Questo significa che ogni modifica alla struttura dei modelli (aggiunta/rimozione di campi, cambio di relazioni, ecc.) viene tracciata e può essere applicata al database in modo controllato.

*   **`python manage.py makemigrations games`:** Genera un file di migrazione Python che descrive le modifiche apportate ai modelli nell'app `games`. Questo file non modifica direttamente il database, ma crea un "piano" per farlo.
*   **`python manage.py migrate`:** Esegue i piani di migrazione (in ordine) e applica i cambiamenti effettivi al database. Questo comando crea anche tutte le tabelle di base di Django se non esistono.

### Considerazioni per l'Ambiente di Produzione

Per un'applicazione destinata a un ambiente di produzione con un carico di lavoro reale, **SQLite non è raccomandato**. È preferibile utilizzare un database relazionale più robusto e scalabile come **PostgreSQL** o **MySQL**.

*   La transizione da SQLite a PostgreSQL/MySQL richiede la modifica del dizionario `DATABASES` nel file `classifica/settings.py` e l'installatione del driver Python appropriato (es. `psycopg2` per PostgreSQL). Successivamente, le migrazioni dovranno essere applicate al nuovo database.

---

## Prerequisiti

Prima di iniziare, assicurati di avere installato sul tuo sistema:

*   **Python 3.10+** (Raccomandiamo una versione stabile, come 3.10, 3.11 o 3.12, per compatibilità con Django 5.x. Nel caso si utilizzi Python 3.14 o versioni Alpha, accertarsi della compatibilità con le librerie.)
*   **pip** (il gestore di pacchetti di Python, solitamente incluso con Python)
*   **Git** (per clonare il repository del progetto)
*   **Un ambiente virtuale** (Conda/Anaconda è fortemente raccomandato per gestire le dipendenze del progetto in modo pulito e isolato).

---

## Setup del Progetto

Segui questi passaggi per configurare e avviare il progetto in locale.

1.  **Clona il Repository:**
    Apri il tuo terminale e clona il repository del progetto:
    ```bash
    git clone <URL_DEL_TUO_REPOSITORY> 
    cd classifica-django
    ```
    *(Sostituisci `<URL_DEL_TUO_REPOSITORY>` con l'URL effettivo del tuo repository Git.)*

2.  **Crea e Attiva un Ambiente Conda (Consigliato):**
    È buona pratica isolare le dipendenze del progetto. Se hai già un ambiente Conda per questo progetto (ad esempio, chiamato `django`), puoi attivarlo direttamente. Se ne crei uno nuovo, dai un nome significativo.
    ```bash
    # Per creare un nuovo ambiente (es. chiamato 'django_env' con Python 3.11):
    conda create -n django_env python=3.11 
    # Per attivare l'ambiente (sostituisci 'django_env' con il nome del tuo ambiente):
    conda activate django_env
    ```
    *(Dopo l'attivazione, il nome dell'ambiente apparirà tra parentesi nel prompt del terminale, es. `(django_env) ...`)*

3.  **Installa le Dipendenze:**
    Con l'ambiente virtuale attivo, installa i pacchetti Python necessari (Django, requests):
    ```bash
    # Se preferisci usare Conda (raccomandato per ambienti Conda):
    conda install django requests 
    # Oppure, se il tuo gestore pacchetti principale è pip:
    # pip install django requests
    ```

4.  **Configura le Credenziali API IGDB:**
    Per la ricerca e l'autocomplete dei giochi, il progetto si connette all'API IGDB. Questa API richiede un'autenticazione tramite Twitch OAuth.

    *   **Ottieni le tue credenziali:**
        1.  Vai sul sito di Twitch Developers (https://dev.twitch.tv/).
        2.  Registra un'applicazione per ottenere un `Client ID` e un `Client Secret`.
        3.  Richiedi l'accesso all'API IGDB tramite il tuo account Twitch Developers.
    *   **Aggiorna `settings.py`:**
        Apri il file `classifica-django/classifica/settings.py` (all'interno della cartella principale del progetto) e aggiorna le seguenti variabili con le tue credenziali reali:
        ```python
        # ... (altre configurazioni) ...

        # Configurazioni per l'integrazione con l'API IGDB (tramite Twitch OAuth)
        IGDB_CLIENT_ID = 'INSERISCI_QUI_IL_TUO_CLIENT_ID_DI_TWITCH'
        IGDB_CLIENT_SECRET = 'INSERISCI_QUI_IL_TUO_CLIENT_SECRET_DI_TWITCH'
        # ... (gli URL dovrebbero essere già corretti) ...
        ```

5.  **Prepara il Database e i File Statici:**
    Applica le migrazioni del database e raccogli i file statici del progetto.
    ```bash
    python manage.py makemigrations games # Crea le migrazioni per la tua app 'games'
    python manage.py migrate             # Applica le migrazioni al database
    python manage.py collectstatic       # Raccoglie tutti i file statici (CSS, JS, immagini)
    ```
    *(**Importante:** Il comando `collectstatic` è cruciale per preparare i file frontend per la produzione. Anche in fase di sviluppo, eseguirlo di tanto in tanto aiuta a:
    *   **Verificare la configurazione:** Ti segnala immediatamente eventuali errori (come la mancata esistenza di una cartella in `STATICFILES_DIRS`).
    *   **Debugging:** Facilita l'individuazione di problemi legati al caricamento dei file statici.
    *   **Aggiornamenti:** Assicura che Django "riscansioni" tutte le posizioni e sia a conoscenza di tutti i file statici disponibili, evitando che il browser o Django stesso utilizzino versioni obsolete in cache.)*

6.  **Crea un Superuser (Amministratore):**
    Questo è necessario per accedere al pannello di amministrazione di Django (`/admin/`) e gestire utenti/giochi manualmente.
    ```bash
    python manage.py createsuperuser
    ```
    Segui le istruzioni nel terminale per impostare username, email e password.

7.  **Avvia il Server di Sviluppo:**
    Infine, avvia il server web locale di Django. **Se stai usando un ambiente Conda specifico, è fondamentale richiamare l'interprete Python direttamente per evitare problemi di `ModuleNotFoundError` o conflitti di PATH.**

    ```bash
    # Assicurati di essere nella directory radice del progetto (classifica-django)
    # Esempio: se il tuo ambiente Conda è 'django_env' e si trova in C:\Users\loren\miniconda3\envs\django_env
    C:\Users\loren\miniconda3\envs\django_env\python.exe manage.py runserver
    ```
    *(Sostituisci `C:\Users\loren\miniconda3\envs\django_env` con il percorso *reale* al tuo interprete Python nell'ambiente Conda attivo. Puoi trovare questo percorso con `conda env list` quando l'ambiente è attivo.)*
    *(Se non stai usando Conda o se il tuo `PATH` di sistema è configurato correttamente, potresti semplicemente usare: `python manage.py runserver`)*

    Il progetto sarà disponibile nel tuo browser all'indirizzo: `http://127.0.0.1:8000/`
    Il pannello di amministrazione di Django sarà su: `http://127.0.0.1:8000/admin/`

---

## Utilizzo del Progetto

Dopo aver avviato il server e configurato tutto:

*   **Home Page:** (`/`) - Il punto di partenza del sito. Troverai un messaggio di benvenuto personalizzato se loggato, e opzioni per loggarti/registrarti o per esplorare direttamente il catalogo.
*   **Registrazione/Login:** Usa i link nella navbar per creare un account o accedere con le tue credenziali.
*   **Aggiungi Gioco:** Se sei loggato, naviga su "Aggiungi Gioco". Potrai inserire manualmente i dettagli o digitare un titolo e poi cliccare "Cerca Suggerimenti" per vedere i suggerimenti (fino a 20) dall'API IGDB. Se non trovi il tuo gioco tra i suggerimenti o vuoi esplorare ulteriormente, clicca il bottone "Se non trovi il tuo gioco, cercalo qui!" per andare alla ricerca completa.
*   **Tutti i Giochi:** (`/giochi/`) - Visualizza la classifica globale dei giochi della community, vota i giochi (+/-) direttamente da qui, e scopri quali sono i top 3 classificati (evidenziati con badge).
*   **Dettaglio Gioco:** Clicca sul titolo di un gioco per vedere la descrizione completa, il genere, l'immagine e l'autore. Qui puoi esprimere il tuo voto da 1 a 10 e lasciare/modificare una recensione.
*   **I Miei Giochi:** (`/giochi/mie_classifiche/`) - Una pagina personalizzata dove puoi gestire i giochi che hai aggiunto (modifica ed elimina tramite bottoni dedicati) e visualizzare tutte le tue recensioni e voti.
*   **Cerca Giochi:** (`/giochi/cerca/`) - La pagina di ricerca avanzata che si interfaccia direttamente con l'API IGDB, con funzionalità di paginazione per esplorare un vasto catalogo di giochi.

---

## Autore

Realizzato con passione da Lorenzo.
