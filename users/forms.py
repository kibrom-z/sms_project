from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import StudentProfile, TeacherProfile
from courses.models import CourseMaterial

class StudentSignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    sex = forms.ChoiceField(choices=StudentProfile.SEX_CHOICES, required=True)
    batch = forms.CharField(max_length=10, required=True)

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "password1", "password2", "sex", "batch")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                sex=self.cleaned_data["sex"],
                batch=self.cleaned_data["batch"]
            )
        return user

class TeacherSignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            TeacherProfile.objects.create(user=user)
        return user

class CourseMaterialForm(forms.ModelForm):
    class Meta:
        model = CourseMaterial
        fields = ["course", "title", "description", "file"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-input",
                "placeholder": "Enter material title"
            }),
            "description": forms.Textarea(attrs={
                "class": "form-textarea",
                "placeholder": "Enter material description",
                "rows": 4
            }),
            "file": forms.FileInput(attrs={
                "class": "form-file-input",
                "accept": ".pdf,.doc,.docx,.ppt,.pptx,.txt,.zip,.rar"
            })
        }

class TeacherDetailsUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "First name"}),
            "last_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Last name"}),
            "email": forms.EmailInput(attrs={"class": "form-input", "placeholder": "Email address"}),
        }

class StudentSubmissionForm(forms.Form):
    message = forms.CharField(
        widget=forms.Textarea(
            attrs={"class": "form-textarea", "rows": 4, "placeholder": "Write a message to your teacher (optional)"}
        ),
        required=False,
    )
    file = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={"class": "form-file-input"}),
    )

class MessageForm(forms.Form):
    text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-textarea", "rows": 3, "placeholder": "Write a message"}),
    )
    file = forms.FileField(required=False, widget=forms.FileInput(attrs={"class": "form-file-input"}))

