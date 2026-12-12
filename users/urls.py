from django.urls import path
from .views import login_dj, prof, logout_user

app_name = "users"


urlpatterns = [
    # path('login/', login_telegram, name = 'login'),
    path('login/', login_dj, name = 'login'),
    path('profile/', prof, name='profile'),
    path('logout/', logout_user, name='logout'),
]
