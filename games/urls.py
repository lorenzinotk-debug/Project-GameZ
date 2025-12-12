from django.urls import path
from . import views

app_name = 'games'

urlpatterns = [
    path('', views.home, name='home'),
    path('giochi/', views.index, name='index'), # Lista giochi
    path('registrazione/', views.registrazione_view, name='registrazione'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('crea_classifica/', views.crea_classifica_view, name='crea_classifica'),
    path('mie_classifiche/', views.mie_classifiche_view, name='mie_classifiche'),

    # Rotte per dettaglio gioco
    path('giochi/<int:pk>/', views.game_detail_view, name='detail'), 
    
    # --- Gestione voti/recensioni ---
    # pulsanti +/- nella pagina 'index'
    path('giochi/<int:pk>/vota/', views.submit_vote_from_index, name='submit_vote_from_index'),
    # voto/recensione dalla pagina 'game_detail'
    path('giochi/<int:pk>/recensisci/', views.submit_review, name='submit_review'),
    
    # --- API di Ricerca e Autocomplete !!!!!---
    path('cerca/', views.search_games_view, name='cerca'),
    path('api/autocomplete_game_search/', views.autocomplete_game_search_api, name='autocomplete_game_search'), 

    # Rotte per Modifica ed Eliminazione Gioco
    path('giochi/<int:pk>/modifica/', views.edit_game_view, name='edit_game'),
    path('giochi/<int:pk>/elimina/', views.delete_game_view, name='delete_game'),
]