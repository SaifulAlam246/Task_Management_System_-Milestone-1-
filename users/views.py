from django.shortcuts import render,redirect,HttpResponse
from django.contrib.auth.forms import UserCreationForm
from users.forms import CustomRegistrationForm
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from users.forms import LoginForm
from django.contrib.auth.tokens import default_token_generator

# Create your views here.

def sign_up(request):
    if request.method=='GET':
        form=CustomRegistrationForm()

    if request.method=='POST':
        form=CustomRegistrationForm(request.POST)
        if form.is_valid():
            user=form.save(commit=False)
            user.set_password(form.cleaned_data.get('password1'))
            user.is_active=False
            user.save()
            messages.success(request,'A Confirmation mail sent,please check your email!')
            redirect('sign-in')
        else:
            print('form is invalid.')    
            

    return render(request,'registration/register.html',{'form':form})      




def sign_in(request):
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return HttpResponse('Login Successful')
    return render(request, 'registration/login.html', {'form': form})


def sign_out(request):
    if request.method == 'POST':
        logout(request)
        return redirect('sign-in')
    
def activate_user(request,user_id,token):
    try:
        user=User.objects.get(id=user_id)
        if default_token_generator.check_token(user,token):
            user.is_active=True
            user.save()
            return redirect('sign-in')
        else:
            return HttpResponse('Invalid Id or Token')

    except User.DoesNotExist:
        return HttpResponse('User Not Found!')         

