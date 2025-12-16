from django.db import models
from django.db.models.signals import post_save, pre_save, m2m_changed, post_delete
from django.dispatch import receiver
from django.core.mail import send_mail

class Employee(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.name

class Task(models.Model):
		# ****New Addded Now****
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed')
    ]
    ##################-Upto Here-###################
    project = models.ForeignKey(
        "Project",
        on_delete=models.CASCADE,
        default=1
    )
    assigned_to = models.ManyToManyField(Employee, related_name='tasks')
    title = models.CharField(max_length=250)
    description = models.TextField()
    due_date = models.DateField()
    
    # ****New Addded Now****
    status = models.CharField(
        max_length=15, choices=STATUS_CHOICES, default="PENDING")
    ##################-Upto Here-###################
    
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # details
		
		# ****New Addded Now****
    def __str__(self):
        return self.title
    ##################-Upto Here-###################
class TaskDetail(models.Model):
    HIGH = 'H'
    MEDIUM = 'M'
    LOW = 'L'
    PRIORITY_OPTIONS = (
        (HIGH, 'High'),
        (MEDIUM, 'Medium'),
        (LOW, 'Low')
    )
    task = models.OneToOneField(
        Task,
        on_delete=models.CASCADE,
        related_name='details',
    )
    # assigned_to = models.CharField(max_length=100)
    priority = models.CharField(
        max_length=1, choices=PRIORITY_OPTIONS, default=LOW)
        
    # ****New Addded Now****
    notes = models.TextField(blank=True, null=True)
		##################-Upto Here-###################
		
		# ****New Addded Now****
    def __str__(self):
        return f"Details form Task {self.task.title}"
    ##################-Upto Here-###################

class Project(models.Model):
    name = models.CharField(max_length=100)
	  
	  # ****New Addded Now****  
    description = models.TextField(blank=True, null=True)
    ##################-Upto Here-###################
    
    start_date = models.DateField()
		
		# ****New Addded Now****
    def __str__(self):
        return self.name
    ##################-Upto Here-###################






@receiver(m2m_changed, sender=Task.assigned_to.through)
def notify_employees_on_task_creation(sender, instance, action, **kwargs):
    if action == 'post_add':
        print(instance, instance.assigned_to.all())
        assigned_emails = [emp.email for emp in instance.assigned_to.all()]
        print("Checking....", assigned_emails)
        send_mail(
            "You Got Hired",
            f"You have been assigned to the task: {instance.title}",
            "saifulctgsaifulctg715@gmail.com",
            assigned_emails,
            fail_silently=False,
        )    