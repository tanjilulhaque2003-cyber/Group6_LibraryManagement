"""URL configuration for library_project."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

admin.site.site_header = "Group 6 Library Admin"
admin.site.site_title = "Library Admin"
admin.site.index_title = "Manage books, authors, members and loans"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("catalog.urls")),
    path("", include("circulation.urls")),
]

# Serve uploaded media files (book covers, author photos) during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
