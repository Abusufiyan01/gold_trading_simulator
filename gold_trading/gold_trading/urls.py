from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # All app URLs (trader + custom admin)
    path('', include('trader.urls')),

    # Django auth URLs (password reset, etc.)
    path('accounts/', include('django.contrib.auth.urls')),
]

# Media files (profile images)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
