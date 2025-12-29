from django.shortcuts import render,redirect,HttpResponse
from django.contrib.auth.forms import UserCreationForm
from users.forms import CustomRegistrationForm
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from users.forms import LoginForm,AssignRoleForm,CreateGroupForm
from django.contrib.auth.models import User,Group
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.decorators import login_required,user_passes_test
from django.db.models import Prefetch
from django.contrib.auth.views import LoginView,LogoutView
from django.views.generic import TemplateView,UpdateView
from users.forms import EditProfileForm
from django.views.generic import CreateView,ListView,View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib.auth.mixins import UserPassesTestMixin
# Create your views here.


def is_admin(user):
    return user.groups.filter(name='Admin').exists()

# def sign_up(request):
#     if request.method=='GET':
#         form=CustomRegistrationForm()

#     if request.method=='POST':
#         form=CustomRegistrationForm(request.POST)
#         if form.is_valid():
#             user=form.save(commit=False)
#             user.set_password(form.cleaned_data.get('password1'))
#             user.is_active=False
#             user.save()
#             messages.success(request,'A Confirmation mail sent,please check your email!')
#             return redirect('sign-in')
#         else:
#             print('form is invalid.')    
            

#     return render(request,'registration/register.html',{'form':form})  

class SignUp(CreateView):
    model=User
    form_class=CustomRegistrationForm
    template_name='registration/register.html'
    success_url='sign-in'

    def form_valid(self,form):
        user=form.save(commit=False)
        user.set_password(form.cleaned_data.get('password1'))
        user.is_active=False
        user.save()
        messages.success(self.request,'A Confirmation mail sent,please check your email!')
    
    def form_invalid(self, form):
        print('Form is invalid',form.errors)
        return super().form_invalid(form)
    

class ProfileView(TemplateView):
    template_name = 'accounts/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        context['username'] = user.username
        context['email'] = user.email
        context['name'] = user.get_full_name()

        profile = getattr(user, 'profile', None)

        if profile and profile.profile_image:
            context['profile_image'] = profile.profile_image.url

        return context

class EditProfileView(UpdateView):
    model = User
    form_class = EditProfileForm
    template_name = 'accounts/update_profile.html'
    context_object_name = 'form'

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        form.save()
        return redirect('profile')


# def sign_in(request):
#     form = LoginForm()
#     if request.method == 'POST':
#         form = LoginForm(data=request.POST)
#         if form.is_valid():
#             user = form.get_user()
#             login(request, user)
#             return redirect('user-dashboard')
#     return render(request, 'registration/login.html', {'form': form})


class CustomLoginView(LoginView):
    form_class=LoginForm

    def get_success_url(self):
        next_url=self.request.GET.get('next')
        return next_url if next_url else super().get_success_url()

# @login_required
# def sign_out(request):
#     if request.method == 'POST':
#         logout(request)
#         return redirect('sign-up')
#     else:
#         messages.error(request,"Something Wrong Here.")
#         return redirect('sign-up')
    
class SignOut(LoginRequiredMixin,LogoutView):
    next_page=reverse_lazy('sign-up') 

    def post(self,request,*args,**kwargs):
        messages.success(request,"You habe Succcessfully Logged Out")
        return super().post(request, *args, **kwargs)
    def get(self,request,*args,**kwargs):
        messages.error(request, "Something went wrong. Please use the logout button.")
        return redirect('sign-up')       
    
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

@user_passes_test(is_admin, login_url='no-permission')
def admin_dashboard(request):
    users = User.objects.prefetch_related(
        Prefetch('groups', queryset=Group.objects.all(), to_attr='all_groups')
    ).all()


    for user in users:
        if user.all_groups:
            user.group_name = user.all_groups[0].name
        else:
            user.group_name = 'No Group Assigned'
    return render(request, 'admin/dashboard.html', {"users": users})


class AdminDashboard(UserPassesTestMixin,ListView):
    model=User
    template_name='admin/dashboard.html'
    context_object_name='users'
    test_func=is_admin
    login_url='no-permission'

    def get_queryset(self):
        users= User.objects.prefetch_related(
            Prefetch('groups', queryset=Group.objects.all(), to_attr='all_groups')
        ).all()

        return users

    def get_context_data(self, **kwargs):
        context= super().get_context_data(**kwargs)
        users=context['users']
        for user in users:
            if user.all_groups:
                user.group_name = user.all_groups[0].name
            else:
                user.group_name = 'No Group Assigned'

        return context        



# @user_passes_test(is_admin,login_url='no-permission')
# def assign_role(request,user_id):
#     user=User.objects.get(id=user_id)
#     form=AssignRoleForm()

#     if request.method=='POST':
#         form =AssignRoleForm(request.POST)
#         if form.is_valid():
#             role=form.cleaned_data.get('role')
#             user.groups.clear()
#             user.groups.add(role)
#             messages.success(request,f"{user.username} is assigned to {role.name}")
#             return redirect('admin-dashboard')
#     return render(request,'admin/assign_role.html',{"form":form})

class AssignRole(LoginRequiredMixin,UserPassesTestMixin,View):
    template_name='admin/assign_role.html'
    test_func= is_admin
    login_url='no-permission'

    def get(self,request,user_id):
        user=User.objects.get(id=user_id)
        form=AssignRoleForm()
        return render(request,self.template_name,{"form":form})
    
    def post(self,request,user_id):
        user=User.objects.get(id=user_id)
        form =AssignRoleForm(request.POST)
        if form.is_valid():
            role=form.cleaned_data.get('role')
            user.groups.clear()
            user.groups.add(role)
            messages.success(request,f"{user.username} is assigned to {role.name}")
            return redirect('admin-dashboard')
        


# @user_passes_test(is_admin,login_url='no-permission')
# def create_group(request):
#     form = CreateGroupForm()
#     if request.method == 'POST':
#         form = CreateGroupForm(request.POST)
#         if form.is_valid():
#             group = form.save()
#             messages.success(request, f"Group {group.name} has been created successfully")
#             return redirect('create-group')

#     return render(request, 'admin/create_group.html', {'form': form})

class CreateGroup(UserPassesTestMixin,CreateView):
    model = Group
    form_class = CreateGroupForm
    template_name = 'admin/create_group.html'
    success_url = reverse_lazy('create-group')
    test_func=is_admin
    login_url='no-permission'

    def form_valid(self, form):
        group = form.save()
        messages.success(self.request, f"Group {group.name} has been created successfully")
        return super().form_valid(form) 


@user_passes_test(is_admin,login_url='no-permission')
def group_list(request):
    groups=Group.objects.all()
    return render(request,'admin/group_list.html',{'groups':groups})

class GroupList(UserPassesTestMixin,ListView):
    model=Group
    template_name='admin/group_list.html'
    context_object_name='groups'

    test_func=is_admin
    login_url='no-permission'

