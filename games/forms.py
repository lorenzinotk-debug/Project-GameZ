from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import GameReview, Game 

# Form di registrazione
class RegistrazioneForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ("email",) # per aggiungere la mail

# Form per voti e recensioni (1-10)
class GameReviewForm(forms.ModelForm):
    class Meta:
        model = GameReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.NumberInput(attrs={'min': 1, 'max': 10, 'placeholder': 'Voto (1-10)'}), 
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Lascia la tua recensione (opzionale)'}),
        }
        labels = {
            'rating': 'Il tuo voto (1-10)', 
            'comment': 'La tua recensione',
        }

#  Form per la creazione e modifica di un Gioco
class GameForm(forms.ModelForm):
    class Meta:
        model = Game
        fields = ['title', 'genre', 'description', 'image_url']
        labels = {
            'title': 'Titolo del Gioco',
            'genre': 'Genere',
            'description': 'Descrizione',
            'image_url': 'URL Immagine (opzionale)',
        }
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }