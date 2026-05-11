from django.contrib import admin
from .models import Suggestion, UserProfile


# ── Inline profile inside User admin ─────────────────────────────────────────
class UserProfileInline(admin.StackedInline):
    model       = UserProfile
    can_delete  = False
    verbose_name_plural = 'Profile'


# ── Extend default UserAdmin ──────────────────────────────────────────────────
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)

admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# ── Suggestion Admin ──────────────────────────────────────────────────────────
@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display   = ('title', 'category', 'status', 'user', 'is_anonymous', 'submitted_at')
    list_filter    = ('category', 'status', 'is_anonymous')
    search_fields  = ('title', 'description', 'user__username')
    readonly_fields = ('submitted_at', 'updated_at')
    ordering       = ('-submitted_at',)

    # Bulk action: mark selected as approved
    actions = ['mark_approved', 'mark_rejected']

    def mark_approved(self, request, queryset):
        queryset.update(status='approved')
        self.message_user(request, f'{queryset.count()} suggestion(s) marked as Approved.')
    mark_approved.short_description = 'Mark selected as Approved'

    def mark_rejected(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f'{queryset.count()} suggestion(s) marked as Rejected.')
    mark_rejected.short_description = 'Mark selected as Rejected'
