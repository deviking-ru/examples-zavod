# config/urls.py

from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView
from django.urls import path, include
from config.custom_admin import custom_admin_site

urlpatterns = [
    
    # Главная страница — добавлено
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    
    # Соцсети
    path('', include('social_django.urls', namespace='social')),

    path('admin/', custom_admin_site.urls),

    # CKEditor
    path('ckeditor/', include('ckeditor_uploader.urls')),
]

# Только для разработки
# if settings.DEBUG:
#     import debug_toolbar
#     urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)