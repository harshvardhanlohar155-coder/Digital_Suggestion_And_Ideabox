from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/',  admin.site.urls),        # Django built-in admin
    path('',        include('suggestions.urls')),  # Our app URLs
]

# ── Customise admin site header ────────────────────────────────────────────────
admin.site.site_header  = 'Suggestion Box Admin'
admin.site.site_title   = 'Suggestion Box'
admin.site.index_title  = 'Administration Panel'
