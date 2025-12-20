from django.shortcuts import render
from django.contrib.auth.models import User

# Create your views here.

def no_permission(request):
    return render(request, 'no_permission.html')

def home(request):
    return render(request,'home.html')


def current_user_info(request,user_id):
    user=User.objects.get(id=user_id)
    return render(request,'current_user_info.html',{'user':user})