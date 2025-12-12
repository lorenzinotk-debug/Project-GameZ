document.addEventListener('DOMContentLoaded', function() {
    // Seleziona gli elementi del DOM necessari
    const titleInput = document.getElementById('id_title'); // Il campo di input del titolo del gioco
    const suggestionsContainer = document.getElementById('autocomplete-suggestions'); // Il div dove mostrare i suggerimenti
    const genreInput = document.getElementById('id_genre'); // Il campo di input del genere
    const imageUrlInput = document.getElementById('id_image_url'); // Il campo di input dell'URL immagine

    // Se questi elementi non esistono nella pagina corrente, non c'è bisogno di attivare l'autocomplete.
    // Questo è utile perché questo script sarà caricato solo sulla pagina crea_classifica.html.
    if (!titleInput || !suggestionsContainer) {
        return;
    }

    let timeoutId; // Variabile per gestire il ritardo dell'autocomplete (debounce)
    const delay = 300; // Ritardo in millisecondi prima di inviare la richiesta API

    // Ascolta l'evento 'input' sul campo del titolo
    titleInput.addEventListener('input', function() {
        clearTimeout(timeoutId); // Cancella qualsiasi timeout precedente
        const query = this.value.trim(); // Ottieni il testo digitato e rimuovi spazi bianchi

        // Se la query è troppo corta, nascondi i suggerimenti e non fare la richiesta API
        if (query.length < 3) {
            suggestionsContainer.innerHTML = '';
            suggestionsContainer.style.display = 'none';
            return;
        }

        // Imposta un timeout per ritardare la richiesta API
        // Questo evita di fare troppe richieste mentre l'utente digita velocemente
        timeoutId = setTimeout(function() {
            // Effettua la richiesta API al nostro endpoint Django per l'autocomplete
            fetch(`/api/autocomplete_game_search/?q=${encodeURIComponent(query)}`)
                .then(response => response.json()) // Parsifica la risposta JSON
                .then(data => {
                    suggestionsContainer.innerHTML = ''; // Pulisci i suggerimenti precedenti
                    if (data.length > 0) {
                        data.forEach(game => {
                            const suggestionItem = document.createElement('div');
                            suggestionItem.classList.add('autocomplete-item'); // Aggiungi una classe per lo stile
                            
                            // Aggiungi l'immagine di copertina se disponibile
                            if (game.cover_url) {
                                const img = document.createElement('img');
                                img.src = game.cover_url;
                                img.alt = game.name;
                                img.classList.add('autocomplete-item-image');
                                suggestionItem.appendChild(img);
                            }

                            // Aggiungi il nome del gioco
                            const nameSpan = document.createElement('span');
                            nameSpan.textContent = game.name;
                            suggestionItem.appendChild(nameSpan);

                            // Aggiungi il genere se disponibile
                            if (game.genre) {
                                const genreSpan = document.createElement('span');
                                genreSpan.textContent = ` (${game.genre})`;
                                genreSpan.classList.add('autocomplete-item-genre');
                                suggestionItem.appendChild(genreSpan);
                            }

                            // Gestisci il click su un suggerimento
                            suggestionItem.addEventListener('click', function() {
                                titleInput.value = game.name; // Compila il campo titolo
                                if (genreInput) {
                                    genreInput.value = game.genre; // Compila il campo genere
                                }
                                if (imageUrlInput) {
                                    imageUrlInput.value = game.cover_url || ''; // Compila il campo URL immagine
                                }
                                suggestionsContainer.innerHTML = ''; // Pulisci e nascondi i suggerimenti
                                suggestionsContainer.style.display = 'none';
                            });
                            suggestionsContainer.appendChild(suggestionItem); // Aggiungi il suggerimento al contenitore
                        });
                        suggestionsContainer.style.display = 'block'; // Mostra il contenitore dei suggerimenti
                    } else {
                        suggestionsContainer.style.display = 'none'; // Nascondi se non ci sono suggerimenti
                    }
                })
                .catch(error => console.error('Error fetching autocomplete suggestions:', error)); // Gestione degli errori
        }, delay);
    });

    // Nascondi i suggerimenti quando si clicca fuori dall'input o dal contenitore dei suggerimenti
    document.addEventListener('click', function(event) {
        if (!titleInput.contains(event.target) && !suggestionsContainer.contains(event.target)) {
            suggestionsContainer.style.display = 'none';
        }
    });
});