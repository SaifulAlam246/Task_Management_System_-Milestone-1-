from django.urls import path
from tasks.views import ManagerDashboard,user_dashboard,create_task,update_task,delete_task,task_details,dashboard,CreateTask
urlpatterns = [
   path("manager-dashboard/",ManagerDashboard.as_view(),name="manager-dashboard"),
   path("user-dashboard/",user_dashboard,name='user-dashboard'),
   path("create-task/",CreateTask.as_view(),name="create-task"),
   path("task/<int:task_id>/details/",task_details,name='task-details'),
   path("update-task/<int:id>/",update_task,name='update-task'),
   path("delete-task/<int:id>/",delete_task,name='delete-task'),
   path('dashboard/',dashboard,name='dashboard'),
]