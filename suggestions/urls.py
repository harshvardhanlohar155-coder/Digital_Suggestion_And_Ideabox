from django.urls import path
from . import views

urlpatterns = [
    # ── Public ──────────────────────────────────────────────────────────────
    path('',                          views.home,              name='home'),
    path('submit/',                   views.submit_suggestion, name='submit_suggestion'),

    # ── Auth ────────────────────────────────────────────────────────────────
    path('register/',                 views.register_view,     name='register'),
    path('login/',                    views.login_view,        name='login'),
    path('logout/',                   views.logout_view,       name='logout'),

    # ── User ────────────────────────────────────────────────────────────────
    path('profile/',                  views.profile_view,      name='profile'),
    path('my-suggestions/',           views.my_suggestions,    name='my_suggestions'),
    path('suggestion/<int:pk>/',      views.suggestion_detail, name='suggestion_detail'),

    # ── Admin Dashboard ──────────────────────────────────────────────────────
    path('dashboard/',                views.admin_dashboard,   name='admin_dashboard'),
    path('dashboard/reply/<int:pk>/', views.admin_reply,       name='admin_reply'),
]
