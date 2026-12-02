from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from decks.views import trigger_500_test

urlpatterns = [
    path('admin/', admin.site.urls),
    path('test-500/', trigger_500_test, name='trigger_500_test'),
    path('', include('accounts.urls')),
    path('decks/', include('decks.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)