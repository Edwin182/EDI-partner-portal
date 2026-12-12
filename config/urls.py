"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from portal.views import home, workbench, edi, development, my_projects, project_detail, milestone_workbench, assign_correction
from django.contrib.auth.views import LoginView, LogoutView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("workbench/", workbench, name="workbench"),
    path("edi/", edi, name="edi"),
    path("development/", development, name="development"),
    path("accounts/login/", LoginView.as_view(template_name="portal/login.html", next_page="my_projects",),name="login",),
    path("accounts/logout/", LogoutView.as_view(next_page="home"), name="logout"),
    path("accounts/password-reset/", auth_views.PasswordResetView.as_view(template_name="portal/password_reset_form.html",), name="password_reset",),
    path("accounts/password-reset/sent/", auth_views.PasswordResetDoneView.as_view(template_name="portal/password_reset_done.html",), name="password_reset_done",),
    path("accounts/reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(template_name="portal/password_reset_confirm.html",), name="password_reset_confirm",),
    path("accounts/reset/complete/", auth_views.PasswordResetCompleteView.as_view(template_name="portal/password_reset_complete.html",), name="password_reset_complete",),
    path("projects/", my_projects, name="my_projects"),
    path("projects/<int:project_id>/", project_detail, name="project_detail"),
    path("projects/<int:project_id>/milestones/<int:milestone_id>/workbench/", milestone_workbench, name="milestone_workbench",),
    path("projects/<int:project_id>/milestones/<int:milestone_id>/attempts/<int:attempt_id>/assign/", assign_correction, name="assign_correction",),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
