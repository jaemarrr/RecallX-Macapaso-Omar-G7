from django import forms

from .models import MAX_CARDS_PER_DECK, Deck, Flashcard

DEFAULT_SUBJECT_CHOICES = [
    'Computer Science',
    'Information Management',
    'Networking',
    'Mathematics',
    'Science',
]
CUSTOM_SUBJECT_VALUE = '__custom__'


class DeckForm(forms.ModelForm):
    subject_choice = forms.ChoiceField(
        label='Subject',
        required=True,
        choices=[],
    )
    custom_subject = forms.CharField(
        label='Custom Subject',
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter a custom subject',
        }),
    )

    class Meta:
        model = Deck
        fields = ('title', 'subject', 'description')
        labels = {
            'title': 'Deck Title',
            'description': 'Description',
        }
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g., Database Normalization & SQL',
            }),
            'subject': forms.HiddenInput(),
            'description': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Optional: add a brief description of this study deck...',
            }),
        }

    def __init__(self, *args, owner=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.owner = owner
        self.fields['description'].required = False
        self.fields['subject'].required = False

        existing_subjects = []
        if owner is not None:
            existing_subjects = list(
                Deck.objects.filter(owner=owner)
                .exclude(subject='')
                .values_list('subject', flat=True)
                .distinct()
            )

        merged_subjects = []
        for item in existing_subjects + DEFAULT_SUBJECT_CHOICES:
            cleaned = item.strip()
            if cleaned and cleaned.lower() not in {s.lower() for s in merged_subjects}:
                merged_subjects.append(cleaned)

        choices = [('', 'Select a subject')]
        choices.extend((subj, subj) for subj in merged_subjects)
        if self.instance and self.instance.pk and self.instance.subject:
            current_subj = self.instance.subject.strip()
            if current_subj and current_subj.lower() not in {s.lower() for s in merged_subjects}:
                choices.append((current_subj, current_subj))
        choices.append((CUSTOM_SUBJECT_VALUE, '+ Enter a custom subject...'))
        self.fields['subject_choice'].choices = choices

        if not self.is_bound:
            initial_subject = (self.instance.subject or '').strip() if self.instance and self.instance.pk else ''
            valid_values = {val for val, _ in choices if val and val != CUSTOM_SUBJECT_VALUE}
            if initial_subject in valid_values:
                self.fields['subject_choice'].initial = initial_subject
            elif initial_subject:
                self.fields['subject_choice'].initial = CUSTOM_SUBJECT_VALUE
                self.fields['custom_subject'].initial = initial_subject

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        if not title:
            raise forms.ValidationError('Deck title is required.')
        if len(title) < 3:
            raise forms.ValidationError('Deck title must be at least 3 characters.')
        if self.owner is not None:
            dupes = Deck.objects.filter(owner=self.owner, title__iexact=title).exclude(pk=self.instance.pk)
            if dupes.exists():
                raise forms.ValidationError('You already have a deck with this title.')
        return title

    def clean_description(self):
        return (self.cleaned_data.get('description') or '').strip()

    def clean(self):
        cleaned_data = super().clean()
        choice = (cleaned_data.get('subject_choice') or '').strip()
        custom = (cleaned_data.get('custom_subject') or '').strip()

        if not choice:
            self.add_error('subject_choice', 'Please select a subject.')
        elif choice == CUSTOM_SUBJECT_VALUE:
            if not custom:
                self.add_error('custom_subject', 'Please enter a custom subject.')
            elif len(custom) > 100:
                self.add_error('custom_subject', 'Subject must be 100 characters or fewer.')
            else:
                cleaned_data['subject'] = custom
        else:
            cleaned_data['subject'] = choice

        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.subject = self.cleaned_data.get('subject', '')
        if self.owner is not None and not instance.owner_id:
            instance.owner = self.owner
        if commit:
            instance.save()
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
        self.deck = deck

    def clean_question(self):
        q = self.cleaned_data['question'].strip()
        if len(q) < 5:
            raise forms.ValidationError('Question must be at least 5 characters.')
        if self.deck.cards.filter(question__iexact=q).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This question already exists in the deck.')
        return q

    def clean_answer(self):
        a = self.cleaned_data['answer'].strip()
        if not a:
            raise forms.ValidationError('Answer cannot be blank.')
        return a

    def clean(self):
        data = super().clean()
        if not self.instance.pk and self.deck.cards.count() >= MAX_CARDS_PER_DECK:
            raise forms.ValidationError(f'A deck can hold at most {MAX_CARDS_PER_DECK} cards.')
        return data