from django.urls import path
from users.views import SignUp,SignOut,AdminDashboard,AssignRole,CreateGroup,GroupList,CustomLoginView,ProfileView,EditProfileView,activate_user
urlpatterns = [
    path('sign-up/',SignUp.as_view(),name='sign-up'),
    path('sign-in/',CustomLoginView.as_view(),name='sign-in'),
    path('sign-out/',SignOut.as_view(),name='sign-out'),
    path('activate/<int:user_id>/<str:token>/',activate_user),
    path('admin-dashboard/',AdminDashboard.as_view(),name='admin-dashboard'),
    path('admin/<int:user_id>/assign-role/',AssignRole.as_view(),name='assign-role'),
    path('create-group/',CreateGroup.as_view(),name='create-group'),
    path('group-list/',GroupList.as_view(),name='group-list'),
    path('profile/',ProfileView.as_view(template_name='accounts/profile.html'),name='profile'),
    path('edit-profile/',EditProfileView.as_view(),name='edit-profile'),
]
