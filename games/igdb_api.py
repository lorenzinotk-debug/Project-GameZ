import requests
import time
from django.conf import settings
from django.core.cache import cache # questo è per usare la chache di django sui nostri cari token

# queste sono le "chiavi": memorizzeremo il token di accesso e il momento della sua scadenza.
# Questo evita di richiedere un nuovo token ad ogni chiamata API
_IGDB_TOKEN_CACHE_KEY = 'igdb_access_token'
_IGDB_TOKEN_EXPIRY_KEY = 'igdb_token_expiry'

def get_igdb_access_token():
    """
    Ottiene un token di accesso Twitch per l'API IGDB.
    """
    token = cache.get(_IGDB_TOKEN_CACHE_KEY)
    expiry = cache.get(_IGDB_TOKEN_EXPIRY_KEY)

    # Se abbiamo un token in cache e non è ancora scaduto, lo usiamo
    if token and expiry and expiry > time.time() + 60:
        return token

    # Altrimenti, il token non è presente o è scaduto, quindi ne richiediamo uno nuovo
    try:
        # mi autentico da settings.py
        url = (
            f'{settings.IGDB_TOKEN_URL}?client_id={settings.IGDB_CLIENT_ID}'
            f'&client_secret={settings.IGDB_CLIENT_SECRET}&grant_type=client_credentials'
        )
        auth_response = requests.post(url)
        auth_response.raise_for_status() # (eccezzione per errori , errori tipo il 401 o il 500)

        data = auth_response.json()
        new_token = data['access_token']
        expires_in = data['expires_in'] # quanto me dura il token

        
        cache_timeout = expires_in - 120 
        if cache_timeout < 0: # verifica timeout
            cache_timeout = 60 # lo dice gia.... cache_timeout

        cache.set(_IGDB_TOKEN_CACHE_KEY, new_token, timeout=cache_timeout)
        cache.set(_IGDB_TOKEN_EXPIRY_KEY, time.time() + cache_timeout, timeout=cache_timeout)

        return new_token
    except requests.exceptions.RequestException as e:
        # ancora in caso di errore nella richiesta del token!
        print(f"Errore durante l'ottenimento del token IGDB: {e}")
        return None

def search_igdb_games(search_query, limit=10, offset=0, fields='name,genres.name,platforms.name,cover.image_id'):
    """
    Esegue una ricerca di giochi sull'API IGDB utilizzando il token di accesso.
    """
    token = get_igdb_access_token()
    if not token:
        # Se non riusciamo a ottenere un token, non possiamo fare la ricerca
        return []

    headers = {
        'Client-ID': settings.IGDB_CLIENT_ID,
        'Authorization': f'Bearer {token}',
        'Accept': 'application/json' # Specifica che ci aspettiamo una risposta JSON
    }

    # IGDB usa una sintassi query specifica (IGQL) me la so dovuto andare a cercare!.
    # Iniziamo la query con i limiti e ggli Offset
    data = f'search "{search_query}"; fields {fields}; limit {limit}; offset {offset};'

    try:
        response = requests.post(settings.IGDB_API_URL, headers=headers, data=data)
        response.raise_for_status() # qua per errori HTTP
        return response.json()
    except requests.exceptions.RequestException as e:
        # sempre in caso di errore mandiamo una lista vuota 
        print(f"Errore durante la ricerca di giochi IGDB: {e}")
        return []

def count_igdb_games(search_query):
    """
    Ottiene il numero totale di giochi corrispondenti a una query dall'API IGDB.
    """
    token = get_igdb_access_token()
    if not token:
        return 0 # Se non c'è token, non possiamo contare ..... logico no ? 

    headers = {
        'Client-ID': settings.IGDB_CLIENT_ID,
        'Authorization': f'Bearer {token}',
        'Accept': 'application/json'
    }

    # query conteggio
    data = f'search "{search_query}";'

    try:
        # API di conteggio
        response = requests.post(f'{settings.IGDB_API_URL}/count', headers=headers, data=data)
        response.raise_for_status() # Controlla errori HTTP
        return response.json().get('count', 0) # Estrae il valore 'count' dalla risposta JSON
    except requests.exceptions.RequestException as e:
        print(f"Errore durante il conteggio dei giochi IGDB: {e}")
        return 0

