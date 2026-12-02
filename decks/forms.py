from django import forms
from django.db import IntegrityError

from .models import MAX_CARDS_PER_DECK, Deck, Flashcard


class DeckForm(forms.ModelForm):
    class Meta:
        model = Deck
        fields = ('title', 'subject', 'description')
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, owner=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.owner = owner or getattr(self.instance, 'owner', None)

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        if len(title) < 3:
            raise forms.ValidationError('Title must be at least 3 characters.')
        if self.owner is not None:
            dupes = (
                Deck.objects.filter(owner=self.owner, title__iexact=title)
                .exclude(pk=self.instance.pk)
            )
            if dupes.exists():
                raise forms.ValidationError('You already have a deck with this title.')
        return title

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.owner is not None and not instance.owner_id:
            instance.owner = self.owner
        if commit:
            try:
                instance.save()
                self.save_m2m()
            except IntegrityError:
                raise forms.ValidationError('You already have a deck with this title.')
        return instance


class FlashcardForm(forms.ModelForm):
    class Meta:
        model = Flashcard
        fields = ('question', 'answer', 'hint')
        widgets = {
            'question': forms.Textarea(attrs={'rows': 3}),
            'answer': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, deck=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.deck = deck or getattr(self.instance, 'deck', None)

    def clean_question(self):
        q = (self.cleaned_data.get('question') or '').strip()
        if len(q) < 5:
            raise forms.ValidationError('Question must be at least 5 characters.')
        if self.deck is not None:
            if self.deck.cards.filter(question__iexact=q).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError('This question already exists in the deck.')
        return q

    def clean_answer(self):
        a = (self.cleaned_data.get('answer') or '').strip()
        if not a:
            raise forms.ValidationError('Answer cannot be blank.')
        return a

    def clean(self):
        cleaned_data = super().clean()
        if self.deck is None:
            raise forms.ValidationError('A valid deck is required.')
        if not self.instance.pk and self.deck.cards.count() >= MAX_CARDS_PER_DECK:
            raise forms.ValidationError(f'A deck can hold at most {MAX_CARDS_PER_DECK} cards.')
        return cleaned_data