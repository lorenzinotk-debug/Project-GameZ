from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import F, Avg, Count
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.views.decorators.http import require_POST
from django.urls import reverse
from django.http import JsonResponse 

from .models import Game, GameReview
from .forms import RegistrazioneForm, GameReviewForm, GameForm 
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import DecimalField

from .igdb_api import search_igdb_games, count_igdb_games 

GAMES_PER_PAGE = 20 

# --- Login/Registrazione/Logout ---
def registrazione_view(request):
    if request.method == "POST":
        form = RegistrazioneForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registrazione avvenuta con successo!")
            return redirect("games:home")
        messages.error(request, "Registrazione fallita. Dati non validi.")
    else:
        form = RegistrazioneForm()
    return render(request, "games/registrazione.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.info(request, f"Benvenuto, {username}!")
                next_url = request.GET.get('next') or request.POST.get('next')
                return redirect(next_url or "games:home")
            else:
                messages.error(request, "Username o password non validi.")
        else:
            messages.error(request, "Username o password non validi.")
    form = AuthenticationForm()
    return render(request, "games/login.html", {"form": form})

@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Sei stato disconnesso con successo.")
    return redirect("games:home")

# --- HOME PAGE ---
def home(request):
    return render(request, "games/home.html")

# --- LISTA DI TUTTI I GIOCHI  ---
def index(request):
    games = Game.objects.annotate(
        avg_rating=Avg('reviews__rating', output_field=DecimalField()),
        total_review_count=Count('reviews')
    ).order_by(F('avg_rating').desc(nulls_last=True), '-total_review_count')

    if request.user.is_authenticated:
        for game in games:
            user_review = game.reviews.filter(user=request.user).first()
            game.user_has_voted = user_review is not None
            game.user_vote_score = user_review.rating if user_review else None
    else:
        for game in games:
            game.user_has_voted = False
            game.user_vote_score = None

    games_with_badges = list(games) 
    
    if games_with_badges:
        if len(games_with_badges) >= 1:
            games_with_badges[0].is_top_one = True
        if len(games_with_badges) >= 2:
            games_with_badges[1].is_top_two = True
        if len(games_with_badges) >= 3:
            games_with_badges[2].is_top_three = True

    context = {
        'games': games_with_badges, 
    }
    return render(request, 'games/index.html', context)

# --- PAGINA DI DETTAGLIO DEL GIOCO E GESTIONE RECENSIONI (1-10) ---
def game_detail_view(request, pk):
    game = get_object_or_404(Game, pk=pk)
    
    initial_form_data = {}
    if request.user.is_authenticated:
        user_review = game.reviews.filter(user=request.user).first()
        if user_review:
            initial_form_data = {'rating': user_review.rating, 'comment': user_review.comment}
    
    form = GameReviewForm(initial=initial_form_data) 

    all_reviews = game.reviews.all().select_related('user').order_by('-created_at')

    context = {
        'game': game,
        'form': form,
        'all_reviews': all_reviews,
    }

    return render(request, 'games/game_detail.html', context)

# --- GESTISCE L'INVIO DI UN VOTO DAI PULSANTI +/- (Pagina Index..... che poi diventa /giochi) ---
@login_required 
@require_POST 
def submit_vote_from_index(request, pk):
    game = get_object_or_404(Game, pk=pk)
    user = request.user
    
    rating_str = request.POST.get('rating')
    try:
        rating = int(rating_str)
        if not (1 <= rating <= 10):
            messages.error(request, "Voto non valido. Deve essere tra 1 e 10.")
            return redirect(request.META.get('HTTP_REFERER', 'games:index'))
    except (TypeError, ValueError):
        messages.error(request, "Voto non valido.")
        return redirect(request.META.get('HTTP_REFERER', 'games:index'))

    review, created = GameReview.objects.update_or_create(
        game=game,
        user=user,
        defaults={'rating': rating}
    )

    if created:
        messages.success(request, f"Hai votato '{game.title}' con {rating}!")
    else:
        messages.success(request, f"Il tuo voto per '{game.title}' è stato aggiornato a {rating}!")
    
    return redirect(request.META.get('HTTP_REFERER', 'games:index'))


# --- INVIO DI VOTO E RECENSIONE ---
@login_required 
@require_POST 
def submit_review(request, pk):
    game = get_object_or_404(Game, pk=pk)
    user = request.user
    
    form = GameReviewForm(request.POST) 
    if form.is_valid(): 
        rating = form.cleaned_data['rating']
        comment = form.cleaned_data['comment']

        review, created = GameReview.objects.update_or_create(
            game=game,
            user=user,
            defaults={'rating': rating, 'comment': comment}
        )

        if created:
            messages.success(request, f"La tua recensione per '{game.title}' è stata aggiunta con successo!")
        else:
            messages.success(request, f"La tua recensione per '{game.title}' è stata aggiornata con successo!")
        
        return redirect('games:detail', pk=game.pk)
    else:
        all_reviews = game.reviews.all().select_related('user').order_by('-created_at')
        
        context = {
            'game': game,
            'form': form,
            'all_reviews': all_reviews,
        }
        messages.error(request, "Errore nella compilazione della recensione. Controlla i dati.")
        return render(request, 'games/game_detail.html', context)


# --- CREA CLASSIFICA  ( ovvero 'aggiungi gioco' ) ---
@login_required
def crea_classifica_view(request):
    initial_data = {
        'title': request.GET.get('title', ''),
        'genre': request.GET.get('genre', ''),
        'image_url': request.GET.get('image_url', '')
    }

    if request.method == 'POST':
        game_title = request.POST.get('title').strip()
        game_genre = request.POST.get('genre').strip()
        game_description = request.POST.get('description').strip()
        game_image_url = request.POST.get('image_url').strip()

        if not game_title or not game_genre:
            messages.error(request, "Titolo e genere sono obbligatori.")
            return render(request, "games/crea_classifica.html", {
                'title': game_title if game_title else initial_data['title'],
                'genre': game_genre if game_genre else initial_data['genre'],
                'description': game_description,
                'image_url': game_image_url if game_image_url else initial_data['image_url']
            })

        if Game.objects.filter(title__iexact=game_title).exists():
            messages.error(request, f"Un gioco con il titolo '{game_title}' esiste già. Impossibile aggiungerlo due volte.")
            return render(request, "games/crea_classifica.html", {
                'title': game_title,
                'genre': game_genre,
                'description': game_description,
                'image_url': game_image_url
            })

        Game.objects.create(
            title=game_title,
            genre=game_genre,
            description=game_description,
            image_url=game_image_url if game_image_url else None,
            user=request.user
        )
        messages.success(request, f"Gioco '{game_title}' aggiunto con successo!")
        return redirect("games:index")

    return render(request, "games/crea_classifica.html", initial_data)


# --- I MIEI GIOCHI ---
@login_required
def mie_classifiche_view(request):
    user_created_games = Game.objects.filter(user=request.user).annotate(
        avg_rating=Avg('reviews__rating', output_field=DecimalField())
    ).order_by(F('avg_rating').desc(nulls_last=True), '-created_at')

    user_reviews = GameReview.objects.filter(user=request.user).select_related('game').order_by('-created_at')

    context = {
        "user_created_games": user_created_games,
        "user_reviews": user_reviews,
    }
    return render(request, "games/mie_classifiche.html", context)


# --- MODIFICA GIOCO (in caso di errori) ---
@login_required 
def edit_game_view(request, pk):
    game = get_object_or_404(Game, pk=pk)

    if game.user != request.user:
        messages.error(request, "Non hai il permesso di modificare questo gioco.")
        return redirect('games:mie_classifiche')

    if request.method == 'POST':
        form = GameForm(request.POST, instance=game)
        if form.is_valid():
            form.save()
            messages.success(request, f"Gioco '{game.title}' aggiornato con successo!")
            return redirect('games:detail', pk=game.pk)
        else:
            messages.error(request, "Errore durante l'aggiornamento del gioco. Controlla i dati.")
    else:
        form = GameForm(instance=game) 

    context = {
        'form': form,
        'game': game,
    }
    return render(request, 'games/edit_game.html', context)


# --- ELIMINA GIOCO (sempre e solo se l ha caricato l utente) ---
@login_required 
def delete_game_view(request, pk):
    game = get_object_or_404(Game, pk=pk)

    if game.user != request.user:
        messages.error(request, "Non hai il permesso di eliminare questo gioco.")
        return redirect('games:mie_classifiche')

    if request.method == 'POST':
        game.delete()
        messages.success(request, f"Gioco '{game.title}' eliminato con successo!")
        return redirect('games:mie_classifiche')
    
    context = {
        'game': game,
    }
    return render(request, 'games/delete_game_confirm.html', context)


# --- RICERCA ---
def search_games_view(request):
    query = request.GET.get('q')
    games = []
    total_results = 0
    page_number = 1 
    total_pages = 1 
    page_numbers_to_display = [] 

    if query:
        try:
            page_number = int(request.GET.get('page', 1))
            if page_number < 1:
                page_number = 1
        except ValueError:
            page_number = 1 

        offset = (page_number - 1) * GAMES_PER_PAGE

        games_data = search_igdb_games(query, limit=GAMES_PER_PAGE, offset=offset, fields='name,genres.name,cover.image_id')
        
        total_results = count_igdb_games(query)

        if total_results > 0:
            total_pages = (total_results + GAMES_PER_PAGE - 1) // GAMES_PER_PAGE 
        else:
            total_pages = 0 

        for game_data in games_data:
            cover_url = None
            if game_data.get('cover') and 'image_id' in game_data['cover']:
                cover_url = f"https://images.igdb.com/igdb/image/upload/t_cover_big/{game_data['cover']['image_id']}.jpg"

            game = {
                'id': game_data.get('id'), 
                'name': game_data.get('name'),
                'genre': ', '.join([g['name'] for g in game_data.get('genres', [])]) if game_data.get('genres') else 'N/D',
                'cover_url': cover_url 
            }
            games.append(game)

        if total_pages > 0:
            page_numbers_to_display.append(1) 

            start_window = max(2, page_number - 2)
            end_window = min(total_pages - 1, page_number + 2)

            if start_window > 2:
                page_numbers_to_display.append('...')

            for p in range(start_window, end_window + 1):
                if p not in page_numbers_to_display: 
                    page_numbers_to_display.append(p)

            if end_window < total_pages - 1:
                page_numbers_to_display.append('...')

            if total_pages > 1 and total_pages not in page_numbers_to_display:
                page_numbers_to_display.append(total_pages)

    context = {
        'query': query,
        'games': games,
        'page_number': page_number,
        'total_pages': total_pages,
        'total_results': total_results,
        'games_per_page': GAMES_PER_PAGE, 
        'page_numbers_to_display': page_numbers_to_display, 
    }
    return render(request, 'games/cerca.html', context)


# --- RICERCA GIOCHI (con l API) ---
def autocomplete_game_search_api(request):
    query = request.GET.get('q', '')
    if not query:
        return JsonResponse([], safe=False)

    # Limite di visualizzazione di 20 elementi (giochi) , nel caso fosse necessario è sempre presente la pagina per cercare i giochi cmq
    games_data = search_igdb_games(query, limit=20, fields='name,genres.name,cover.image_id')
    
    suggestions = []
    for game_data in games_data:
        cover_url = None
        if game_data.get('cover') and 'image_id' in game_data['cover']:
            cover_url = f"https://images.igdb.com/igdb/image/upload/t_cover_small/{game_data['cover']['image_id']}.jpg"

        suggestions.append({
            'id': game_data.get('id'),
            'name': game_data.get('name'),
            'genre': ', '.join([g['name'] for g in game_data.get('genres', [])]) if game_data.get('genres') else '',
            'cover_url': cover_url 
        })

    return JsonResponse(suggestions, safe=False)