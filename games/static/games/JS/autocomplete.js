document.addEventListener('DOMContentLoaded', function() {
    // Seleziona gli elementi del DOM necessari
    const titleInput = document.getElementById('id_title'); // Il campo di input del titolo del gioco
    const suggestionsContainer = document.getElementById('autocomplete-suggestions'); // Il div dove mostrare i suggerimenti
    const genreInput = document.getElementById('id_genre'); // Il campo di input del genere
    const imageUrlInput = document.getElementById('id_image_url'); // Il campo di input dell'URL immagine

    // se non ci sono questi elementi, nada autocomplete
    // in quel caso sarà caricato solo sulla pagina crea_classifica.html.
    if (!titleInput || !suggestionsContainer) {
        return;
    }

    let timeoutId; // il ritardo della query
    const delay = 300; // delay per la richiesta API

    // Listener per il titolo
    titleInput.addEventListener('input', function() {
        clearTimeout(timeoutId); // puliamo i timeout
        const query = this.value.trim(); // Ottieni il testo digitato e rimuovi spazi bianchi

        // limite caratteri per effettuare la query (3)
        if (query.length < 3) {
            suggestionsContainer.innerHTML = '';
            suggestionsContainer.style.display = 'none';
            return;
        }

        // Imposta un timeout per ritardare la richiesta API
        // Questo evita di fare troppe richieste mentre l'utente digita velocemente
        timeoutId = setTimeout(function() {
            // Manda la richiesta dall API all'endpoint Django
            // Limite 20
            fetch(`/api/autocomplete_game_search/?q=${encodeURIComponent(query)}`)
                .then(response => response.json()) // conversione stringa in JSON
                .then(data => {
                    suggestionsContainer.innerHTML = ''; // Pulisci i suggerimenti precedenti
                    if (data.length > 0) {
                        data.forEach(game => {
                            const suggestionItem = document.createElement('div');
                            suggestionItem.classList.add('autocomplete-item'); // classe stile
                            
                            // Aggiungi l'immagine
                            if (game.cover_url) {
                                const img = document.createElement('img');
                                img.src = game.cover_url;
                                img.alt = game.name;
                                img.classList.add('autocomplete-item-image');
                                suggestionItem.appendChild(img);
                            }

                            // Aggiungi il nome 
                            const nameSpan = document.createElement('span');
                            nameSpan.textContent = game.name;
                            suggestionItem.appendChild(nameSpan);

                            // Aggiungi il genere
                            if (game.genre) {
                                const genreSpan = document.createElement('span');
                                genreSpan.textContent = ` (${game.genre})`;
                                genreSpan.classList.add('autocomplete-item-genre');
                                suggestionItem.appendChild(genreSpan);
                            }

                            // click su suggerimento
                            suggestionItem.addEventListener('click', function() {
                                titleInput.value = game.name; // il titolo
                                if (genreInput) {
                                    genreInput.value = game.genre; // il  genere
                                }
                                if (imageUrlInput) {
                                    imageUrlInput.value = game.cover_url || ''; //infila l'URL immagine
                                }
                                suggestionsContainer.innerHTML = ''; // pulizia suggerimenti
                                suggestionsContainer.style.display = 'none';
                            });
                            suggestionsContainer.appendChild(suggestionItem); // Aggiungi il suggerimento
                        });
                        suggestionsContainer.style.display = 'block'; // appare lista suggerimenti !!!!! 
                    } else {
                        suggestionsContainer.style.display = 'none'; // Nascondi se non ci sono suggerimenti
                    }
                })
                .catch(error => console.error('Error fetching autocomplete suggestions:', error)); // Gestione degli errori
        }, delay);
    });

    // Nascondi i suggerimenti quando si clicca fuori 
    document.addEventListener('click', function(event) {
        if (!titleInput.contains(event.target) && !suggestionsContainer.contains(event.target)) {
            suggestionsContainer.style.display = 'none';
        }
    });

    // per nascondere i suggerimenti 
    function hideAutocompleteSuggestions() {
        suggestionsContainer.style.display = 'none';
    }

    if (genreInput) {
        genreInput.addEventListener('focus', hideAutocompleteSuggestions);
    }
    if (imageUrlInput) {
        imageUrlInput.addEventListener('focus', hideAutocompleteSuggestions);
    }
});