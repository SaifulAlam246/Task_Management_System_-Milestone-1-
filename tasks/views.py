from django.shortcuts import render,redirect
from django.http import *
from tasks.forms import TaskModelForm,TaskDetailModelForm
from tasks.models import *
from datetime import *
from django.db.models import *
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test, login_required, permission_required
# Create your views here.


def is_manager(user):
    return user.groups.filter(name='Manager').exists()


def is_employee(user):
    return user.groups.filter(name='User').exists()

def is_admin(user):
    return user.groups.filter(name='Admin').exists()



# @user_passes_test(is_manager, login_url='no-permission')
def manager_dashboard(request):
    tasks=Task.objects.select_related('details').prefetch_related('assigned_to').all()
    type=request.GET.get('type','all')

    counts=Task.objects.aggregate(
        total=Count('id'),
        completed=Count('id',filter=Q(status='COMPLETED')),
        in_progress=Count('id',filter=Q(status='IN_PROGRESS')),
        pending=Count('id',filter=Q(status='PENDING')),
    )
  
    base_query=Task.objects.select_related('details').prefetch_related('assigned_to')
    
    if type=='completed':
        tasks=base_query.filter(status='COMPLETED')
    elif type=='in-progress':
        tasks=base_query.filter(status='IN_PROGRESS')
    elif type=='pending':
        tasks=base_query.filter(status='PENDING')
    elif type=='all':
        tasks=base_query.all()

    context={
        "tasks":tasks,
        "counts":counts
    }

    return render(request,"dashboard/manager_dashboard.html",context)

@login_required
def user_dashboard(request):
    return render(request,"user-dashboard.html")

def form_veiw(request):
    
    task_form=TaskModelForm()
    task_detail_form=TaskDetailModelForm()
    
    if request.method=="POST":
        task_form=TaskModelForm(request.POST)
        task_detail_form=TaskDetailModelForm(request.POST)
        if task_form.is_valid() and task_detail_form.is_valid():
            task=task_form.save()
            task_detail=task_detail_form.save(commit=False)
            task_detail.task=task
            task_detail.save()

        messages.success(request,"Task Created Successfully")
        return redirect('form-view')    
               

    context={"task_form":task_form,"task_detail_form":task_detail_form}
    return render(request,"dashboard/create-form.html",context)


def update_task(request,id):
    task=Task.objects.get(id=id)
    task_form=TaskModelForm(instance=task)
    if task.details:
        task_detail_form=TaskDetailModelForm(instance=task.details)
    if request.method=="POST":
        task_form=TaskModelForm(request.POST,instance=task)
        task_detail_form=TaskDetailModelForm(request.POST,instance=task.details)
        if task_form.is_valid() and task_detail_form.is_valid():
            task=task_form.save()
            task_detail=task_detail_form.save(commit=False)
            task_detail.task=task
            task_detail.save()

        messages.success(request,"Task Updated Successfully")
        return redirect('update-task',id)    
               

    context={"task_form":task_form,"task_detail_form":task_detail_form}
    return render(request,"dashboard/create-form.html",context)

def delete_task(request,id):
    if request.method=='POST':
        task=Task.objects.get(id=id)
        task.delete()
        messages.success(request,'Task Deleted Successfully')
        return redirect('manager-dashboard')
    else:
        messages.error(request,'Something went Wrong')
        return redirect('admin-dashboard')
    

@login_required
@permission_required("tasks.view_task", login_url='no-permission')
def task_details(request, task_id):
    task = Task.objects.get(id=task_id)
    status_choices = Task.STATUS_CHOICES

    if request.method == 'POST':
        selected_status = request.POST.get('task_status')
        print(selected_status)
        task.status = selected_status
        task.save()
        return redirect('task-details', task.id)

    return render(request, 'task_details.html', {"task": task, 'status_choices': status_choices})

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