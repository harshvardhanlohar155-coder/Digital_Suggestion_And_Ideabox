from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import Suggestion, UserProfile, CATEGORY_CHOICES


# ─── Registration Form ────────────────────────────────────────────────────────
class RegisterForm(UserCreationForm):
    """Extends the built-in form with an e-mail field."""
    email = forms.EmailField(required=True, help_text="Required. Enter a valid e-mail address.")

    class Meta:
        model  = User
        fields = ('username', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            # Auto-create linked profile
            UserProfile.objects.get_or_create(user=user)
        return user


# ─── Profile Update Form ──────────────────────────────────────────────────────
class UserProfileForm(forms.ModelForm):
    """Lets users edit their bio on the profile page."""
    class Meta:
        model  = UserProfile
        fields = ('bio',)
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us a bit about yourself…'}),
        }


# ─── Suggestion Submission Form ───────────────────────────────────────────────
class SuggestionForm(forms.ModelForm):
    """Form shown to any visitor (logged-in or anonymous)."""
    is_anonymous = forms.BooleanField(
        required=False,
        label='Submit anonymously',
        help_text='Your name will not be shown if you check this box.',
    )

    class Meta:
        model  = Suggestion
        fields = ('title', 'description', 'category', 'is_anonymous')
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Short, descriptive title…',
                'class': 'form-control',
            }),
            'description': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Describe your idea, complaint, or feedback in detail…',
                'class': 'form-control',
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._user = user
        # Hide anonymous checkbox for guests — they're always anonymous
        if user and not user.is_authenticated:
            self.fields.pop('is_anonymous')

    def save(self, commit=True):
        suggestion = super().save(commit=False)
        if self._user and self._user.is_authenticated:
            if not suggestion.is_anonymous:
                suggestion.user = self._user
        else:
            suggestion.is_anonymous = True
        if commit:
            suggestion.save()
        return suggestion


# ─── Admin Status / Reply Form ────────────────────────────────────────────────
class AdminReplyForm(forms.ModelForm):
    """Used in the admin dashboard to update status and add a reply."""
    class Meta:
        model  = Suggestion
        fields = ('status', 'admin_reply')
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'admin_reply': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Write your reply or feedback here…',
            }),
        }
