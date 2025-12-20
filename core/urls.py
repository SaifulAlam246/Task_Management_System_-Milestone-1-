from django.urls import path
from core.views import no_permission,home,current_user_info

urlpatterns = [
    path('no-permission/',no_permission,name='no-permission'),
    path('home/',home,name='home'),
    path('user-info/<int:user_id>/',current_user_info,name='current-user-info'),
]
