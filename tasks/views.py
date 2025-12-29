from django.shortcuts import render,redirect
from django.http import *
from tasks.forms import TaskModelForm,TaskDetailModelForm
from tasks.models import *
from datetime import *
from django.db.models import *
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test, login_required, permission_required
from django.views import View
from django.utils.decorators import method_decorator
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.views.generic.base import ContextMixin
from django.views.generic import ListView,DetailView
# Create your views here.,TemplateView,De


def is_manager(user):
    return user.groups.filter(name='Manager').exists()


def is_employee(user):
    return user.groups.filter(name='User').exists()

def is_admin(user):
    return user.groups.filter(name='Admin').exists()



# @user_passes_test(is_manager, login_url='no-permission')
# def manager_dashboard(request):
#     tasks=Task.objects.select_related('details').prefetch_related('assigned_to').all()
#     type=request.GET.get('type','all')

#     counts=Task.objects.aggregate(
#         total=Count('id'),
#         completed=Count('id',filter=Q(status='COMPLETED')),
#         in_progress=Count('id',filter=Q(status='IN_PROGRESS')),
#         pending=Count('id',filter=Q(status='PENDING')),
#     )
  
#     base_query=Task.objects.select_related('details').prefetch_related('assigned_to')
    
#     if type=='completed':
#         tasks=base_query.filter(status='COMPLETED')
#     elif type=='in-progress':
#         tasks=base_query.filter(status='IN_PROGRESS')
#     elif type=='pending':
#         tasks=base_query.filter(status='PENDING')
#     elif type=='all':
#         tasks=base_query.all()

#     context={
#         "tasks":tasks,
#         "counts":counts
#     }

#     return render(request,"dashboard/manager_dashboard.html",context)

@method_decorator([login_required,user_passes_test(is_manager),user_passes_test(is_admin)],name='dispatch')
class ManagerDashboard(ListView):
    template_name="dashboard/manager_dashboard.html"
    context_object_name="tasks"

    def get_queryset(self):
        type_para=request.GET.get('type','all')
        base_query=Task.objects.select_related('details').prefetch_related('assigned_to')

        if type=='completed':
            tasks=base_query.filter(status='COMPLETED')
        elif type=='in-progress':
            tasks=base_query.filter(status='IN_PROGRESS')
        elif type=='pending':
            tasks=base_query.filter(status='PENDING')
        elif type=='all':
            tasks=base_query.all()

    def get_context_data(self, **kwargs):
        context =super().get_context_data(**kwargs)

        counts=Task.objects.aggregate(
            total=Count('id'),
            completed=Count('id',filter=Q(status='COMPLETED')),
            in_progress=Count('id',filter=Q(status='IN_PROGRESS')),
            pending=Count('id',filter=Q(status='PENDING')),
        )
        context['counts']=counts

        return context
   

# @login_required
# def user_dashboard(request):
#     return render(request,"user-dashboard.html")

class UserDashboard(LoginRequiredMixin,ListView):
    template_name="user-dashboard.html"

    def get_queryset(self):
        pass


# def create_task(request):
    
#     task_form=TaskModelForm()
#     task_detail_form=TaskDetailModelForm()
    
#     if request.method=="POST":
#         task_form=TaskModelForm(request.POST)
#         task_detail_form=TaskDetailModelForm(request.POST,request.FILES)
#         if task_form.is_valid() and task_detail_form.is_valid():
#             task=task_form.save()
#             task_detail=task_detail_form.save(commit=False)
#             task_detail.task=task
#             task_detail.save()

#         messages.success(request,"Task Created Successfully")
#         return redirect('create-task')    
               

#     context={"task_form":task_form,"task_detail_form":task_detail_form}
#     return render(request,"dashboard/create_task.html",context)

class CreateTask(ContextMixin,LoginRequiredMixin,PermissionRequiredMixin,View):
    """For Creating Task"""
    permission_required = 'tasks.add_task'
    login_url='sign-in'
    template_name='dashboard/create_task.html'

    def get_context_data(self, **kwargs):
        context= super().get_context_data(**kwargs)
        context['task_form']=kwargs.get('task_form',TaskModelForm())
        context['task_detail_form']=kwargs.get('task_detail_form',TaskDetailModelForm())
        return context
    
    def get(self,request,*args,**kwargs):
        context=self.get_context_data()
        return render(request,self.template_name,context)
    
    def post(self,request,*args,**kwargs):
        task_form=TaskModelForm(request.POST)
        task_detail_form=TaskDetailModelForm(request.POST,request.FILES)
        if task_form.is_valid() and task_detail_form.is_valid():
            task=task_form.save()
            task_detail=task_detail_form.save(commit=False)
            task_detail.task=task
            task_detail.save()

        messages.success(request,"Task Created Successfully")
        context=self.get_context_data(task_form=task_form,task_detail_form=task_detail_form)
        return render(request,self.template_name,context)
        


# def update_task(request,id):
#     task=Task.objects.get(id=id)
#     task_form=TaskModelForm(instance=task)
#     if task.details:
#         task_detail_form=TaskDetailModelForm(instance=task.details)
#     if request.method=="POST":
#         task_form=TaskModelForm(request.POST,instance=task)
#         task_detail_form=TaskDetailModelForm(request.POST,instance=task.details)
#         if task_form.is_valid() and task_detail_form.is_valid():
#             task=task_form.save()
#             task_detail=task_detail_form.save(commit=False)
#             task_detail.task=task
#             task_detail.save()

#         messages.success(request,"Task Updated Successfully")
#         return redirect('update-task',id)    
               

#     context={"task_form":task_form,"task_detail_form":task_detail_form}
#     return render(request,"dashboard/create-form.html",context)

class UpdateTask(LoginRequiredMixin,View):
    template_name="dashboard/create-task.html"

    def get(self,request,id,*args,**kwargs):
        task=Task.objects.get(id=id)
        task_form=TaskModelForm(instance=task)
        if task.details:
            task_detail_form=TaskDetailModelForm(instance=task.details)
        context={"task_form":task_form,"task_detail_form":task_detail_form}
        return render(request,self.template_name,context)
    def post(self,request,id,*args,**kwargs):
        task=Task.objects.get(id=id)
        task_form=TaskModelForm(request.POST,instance=task)
        if task.details:
            task_detail_form=TaskDetailModelForm(request.POST,request.FILES,instance=task.details)
        if task_form.is_valid() and task_detail_form.is_valid():
            task=task_form.save()
            task_detail=task_detail_form.save(commit=False)
            task_detail.task=task
            task_detail.save()

        messages.success(request,"Task Updated Successfully")
        return redirect('update-task',id)




# def delete_task(request,id):
#     if request.method=='POST':
#         task=Task.objects.get(id=id)
#         task.delete()
#         messages.success(request,'Task Deleted Successfully')
#         return redirect('manager-dashboard')
#     else:
#         messages.error(request,'Something went Wrong')
#         return redirect('admin-dashboard')
    
class DeleteTask(LoginRequiredMixin,PermissionRequiredMixin,View):
    permission_required = 'tasks.delete_task'
    login_url='sign-in'

    def get(self,request,id,*args,**kwargs):
        messages.error(request,'Something went Wrong')
        return redirect('dashboard')
    
    def post(self,request,id,*args,**kwargs):
        task=Task.objects.get(id=id)
        task.delete()
        messages.success(request,'Task Deleted Successfully')
        return redirect('manager-dashboard')



# @login_required
# @permission_required("tasks.view_task", login_url='no-permission')
# def task_details(request, task_id):
#     task = Task.objects.get(id=task_id)
#     status_choices = Task.STATUS_CHOICES

#     if request.method == 'POST':
#         selected_status = request.POST.get('task_status')
#         task.status = selected_status
#         task.save()
#         return redirect('task-details', task.id)

#     return render(request, 'task_details.html', {"task": task, 'status_choices': status_choices})

class TaskDetails(LoginRequiredMixin,PermissionRequiredMixin,DetailView):
    model=Task
    template_name='task_details.html'
    context_object_name='task'
    permission_required='tasks.view_task'
    login_url='no-permission'
    pk_url_kwarg='task_id'

    def get_context_data(self, **kwargs):
        context= super().get_context_data(**kwargs)
        context['status_choices']=Task.STATUS_CHOICES
        return context
    def post(self,request,id,*args,**kwargs): 
        task=self.get_object() 
        selected_status = request.POST.get('task_status')
        task.status=selected_status
        task.save()

        return redirect('task_details',task_id=task.id)


@login_required
def dashboard(request):
    if is_admin(request.user):
        return redirect('admin-dashboard')
    elif is_employee(request.user):
        return redirect('user-dashboard')
    elif is_manager(request.user):
        return redirect('manager-dashboard')
    else:
        return redirect('no-permission')