from django.contrib import admin
from .models import Game, GameReview # <--- Importa anche GameReview

admin.site.register(Game)
admin.site.register(GameReview) # <--- Registra il modello GameReview