from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q

from .models import Suggestion, UserProfile
from .forms  import RegisterForm, UserProfileForm, SuggestionForm, AdminReplyForm


# ────────────────────────────────────────────────────────────────────────────────
# Helper
# ────────────────────────────────────────────────────────────────────────────────

def is_admin(user):
    """Return True if the user is staff / superuser."""
    return user.is_authenticated and user.is_staff


# ────────────────────────────────────────────────────────────────────────────────
# Public / Auth Views
# ────────────────────────────────────────────────────────────────────────────────

def home(request):
    """Landing page with aggregate statistics."""
    total    = Suggestion.objects.count()
    pending  = Suggestion.objects.filter(status='pending').count()
    approved = Suggestion.objects.filter(status='approved').count()
    context  = {'total': total, 'pending': pending, 'approved': approved}
    return render(request, 'suggestions/home.html', context)


def register_view(request):
    """User registration."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    """User login."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect(request.GET.get('next', 'home'))
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    """User logout (POST only to prevent CSRF issues)."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


# ────────────────────────────────────────────────────────────────────────────────
# Profile
# ────────────────────────────────────────────────────────────────────────────────

@login_required
def profile_view(request):
    """Show and update the current user's profile."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'suggestions/profile.html', {'form': form, 'profile': profile})


# ────────────────────────────────────────────────────────────────────────────────
# Suggestion Views
# ────────────────────────────────────────────────────────────────────────────────

def submit_suggestion(request):
    """Any visitor (logged-in or not) can submit a suggestion."""
    if request.method == 'POST':
        form = SuggestionForm(request.POST, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Your suggestion has been submitted! Thank you.')
            return redirect('home')
    else:
        form = SuggestionForm(user=request.user)

    return render(request, 'suggestions/submit.html', {'form': form})


@login_required
def my_suggestions(request):
    """Logged-in users see their own suggestions with status."""
    suggestions = Suggestion.objects.filter(user=request.user)
    
    # Calculate stats for the user
    pending_count = suggestions.filter(status='pending').count()
    approved_count = suggestions.filter(status='approved').count()
    replied_count = suggestions.exclude(admin_reply='').count()
    
    context = {
        'suggestions': suggestions,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'replied_count': replied_count,
    }
    return render(request, 'suggestions/my_suggestions.html', context)


@login_required
def suggestion_detail(request, pk):
    """Detail view for a single suggestion (owner only)."""
    suggestion = get_object_or_404(Suggestion, pk=pk)

    # Only the owner (or staff) may view
    if suggestion.user != request.user and not request.user.is_staff:
        messages.error(request, 'You are not allowed to view this suggestion.')
        return redirect('my_suggestions')

    return render(request, 'suggestions/detail.html', {'suggestion': suggestion})


# ────────────────────────────────────────────────────────────────────────────────
# Admin Dashboard Views
# ────────────────────────────────────────────────────────────────────────────────

@user_passes_test(is_admin)
def admin_dashboard(request):
    """
    Custom admin dashboard — lists all suggestions.
    Supports filtering by category and/or status via GET params.
    """
    suggestions = Suggestion.objects.all()

    category = request.GET.get('category', '')
    status   = request.GET.get('status',   '')
    search   = request.GET.get('search',   '')

    if category:
        suggestions = suggestions.filter(category=category)
    if status:
        suggestions = suggestions.filter(status=status)
    if search:
        suggestions = suggestions.filter(
            Q(title__icontains=search) | Q(description__icontains=search)
        )

    context = {
        'suggestions': suggestions,
        'category':    category,
        'status':      status,
        'search':      search,
        'total':       Suggestion.objects.count(),
        'pending':     Suggestion.objects.filter(status='pending').count(),
        'reviewed':    Suggestion.objects.filter(status='reviewed').count(),
        'approved':    Suggestion.objects.filter(status='approved').count(),
        'rejected':    Suggestion.objects.filter(status='rejected').count(),
    }
    return render(request, 'suggestions/admin_dashboard.html', context)


@user_passes_test(is_admin)
def admin_reply(request, pk):
    """Admin updates status and/or adds a reply to a suggestion."""
    suggestion = get_object_or_404(Suggestion, pk=pk)

    if request.method == 'POST':
        form = AdminReplyForm(request.POST, instance=suggestion)
        if form.is_valid():
            form.save()
            messages.success(request, f'Suggestion #{pk} updated successfully.')
            return redirect('admin_dashboard')
    else:
        form = AdminReplyForm(instance=suggestion)

    return render(request, 'suggestions/admin_reply.html', {
        'form': form,
        'suggestion': suggestion,
    })
