from django.db import models
from django.contrib.auth.models import User


# ─── Category Choices ────────────────────────────────────────────────────────
CATEGORY_CHOICES = [
    ('idea',      'Idea'),
    ('complaint', 'Complaint'),
    ('feedback',  'Feedback'),
]

# ─── Status Choices ───────────────────────────────────────────────────────────
STATUS_CHOICES = [
    ('pending',  'Pending'),
    ('reviewed', 'Reviewed'),
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
]


class UserProfile(models.Model):
    """Extended profile linked 1-to-1 with Django's built-in User."""
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio        = models.TextField(blank=True, null=True)
    avatar_url = models.URLField(blank=True, null=True)  # optional profile image URL

    def __str__(self):
        return f"Profile of {self.user.username}"


class Suggestion(models.Model):
    """Core suggestion submitted by a logged-in user or anonymously."""

    # If null → anonymous submission
    user        = models.ForeignKey(
        User, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='suggestions'
    )
    is_anonymous = models.BooleanField(default=False)

    title       = models.CharField(max_length=200)
    description = models.TextField()
    category    = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='idea')
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES,   default='pending')

    # Admin reply / feedback
    admin_reply = models.TextField(blank=True, null=True)

    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-submitted_at']   # newest first

    def __str__(self):
        submitter = "Anonymous" if self.is_anonymous else (self.user.username if self.user else "Unknown")
        return f"[{self.get_category_display()}] {self.title} – {submitter}"

    def get_status_badge_class(self):
        """Return a Bootstrap badge colour class based on current status."""
        return {
            'pending':  'bg-warning text-dark',
            'reviewed': 'bg-info text-dark',
            'approved': 'bg-success',
            'rejected': 'bg-danger',
        }.get(self.status, 'bg-secondary')
