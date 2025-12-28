import re
from django import forms
from django.contrib.auth.models import User,Group,Permission
from tasks.forms import FormMixin
from django.contrib.auth.forms import AuthenticationForm



class CustomRegistrationForm(forms.ModelForm):
    password1 = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name',
                  'password1', 'confirm_password', 'email']
        
    def clean_email(self):
        email = self.cleaned_data.get('email')
        email_exists = User.objects.filter(email=email).exists()

        if email_exists:
          raise forms.ValidationError("Email already exists")
        return email

    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        errors = []
        if len(password1) < 8:
            errors.append('Password must be at least 8 characters long.')
        if not re.search(r'[A-Z]', password1):
            errors.append('Password must include at least one uppercase letter.')
        if not re.search(r'[a-z]', password1):
            errors.append('Password must include at least one lowercase letter.')
        if not re.search(r'[0-9]', password1):
            errors.append('Password must include at least one number.')
        if not re.search(r'[@#$%^&+=]', password1):
            errors.append('Password must include at least one special character.')
        if errors:
            raise forms.ValidationError(errors)
        return password1
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        confirm_password = cleaned_data.get('confirm_password')
        if password1 and confirm_password and password1 != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data
    


class LoginForm(FormMixin, AuthenticationForm):
    def __init__(self, *arg, **kwargs):
        super().__init__(*arg, **kwargs)


class AssignRoleForm(FormMixin, forms.Form):
    role = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        empty_label="Select a Role"
    )

class CreateGroupForm(FormMixin, forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False,
        label='Assign Permission'
    )
    class Meta:
        model = Group
        fields = ['name', 'permissions']

class EditProfileForm(FormMixin,forms.ModelForm):
    class Meta:
        model=User
        fields=['email','first_name','last_name']

    bio=forms.CharField(required=False,widget=forms.Textarea,label='Bio')   
    profile_image=forms.ImageField(required=False,label='profile_image')

    def __init__(self,*args,**kwargs):
        self.userprofile=kwargs.pop('userprofile',None)
        super().__init__(*args,**kwargs)

        if self.userprofile:
            self.fields['bio'].initial= self.userprofile.bio
            self.fields['profile_image'].initial=self.userprofile.profile_image

    def  save(self,commit=True):
        user = super().save(commit=False)

        if self.userprofile:
            self.userprofile.bio=self.cleaned_data.get('bio')
            self.userprofile.profile_image=self.cleaned_data.get('profile_image')

            if commit:
                self.userprofile.save()

        if commit:
            user.save()

        return user               

    