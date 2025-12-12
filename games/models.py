from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg

class Game(models.Model):
    
    title = models.CharField(max_length=200, verbose_name="Titolo", unique=True)
   
    genre = models.CharField(max_length=100, verbose_name="Genere")
    description = models.TextField(verbose_name="Descrizione", blank=True)
    image_url = models.URLField(max_length=500, blank=True, null=True, help_text="URL di un'immagine per il gioco")
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Creatore")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Data Creazione")

    @property
    def average_rating(self):
        avg_data = self.reviews.aggregate(Avg('rating'))
        avg_val = avg_data['rating__avg']
        return round(avg_val, 1) if avg_val is not None else 0.0
    
    @property
    def review_count(self):
        return self.reviews.count()

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'games_game'
        ordering = ['title']
        verbose_name = "Gioco"
        verbose_name_plural = "Giochi"


class GameReview(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='reviews', verbose_name="Gioco")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utente")
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        verbose_name="Voto (1-10)"
    )
    comment = models.TextField(blank=True, verbose_name="Recensione")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Data Recensione")

    class Meta:
        unique_together = ('user', 'game') 
        ordering = ['-created_at']
        verbose_name = "Recensione/Voto Gioco"
        verbose_name_plural = "Recensioni/Voti Giochi"

    def __str__(self):
        return f'{self.user.username} ha votato {self.rating}/10 per {self.game.title}'