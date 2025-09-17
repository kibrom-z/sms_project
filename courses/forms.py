from django import forms
from .models import Grade, CourseMaterial, StudentSubmission, Message

class GradeForm(forms.ModelForm):
    class Meta:
        model = Grade
        fields = ['score', 'letter']
        widgets = {
            'score': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'max': '100',
                'step': '0.01',
                'placeholder': 'Enter score (0-100)'
            }),
            'letter': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., A, B+, C-',
                'maxlength': '2'
            })
        }

    def clean_score(self):
        score = self.cleaned_data.get('score')
        if score is not None:
            if score < 0 or score > 100:
                raise forms.ValidationError("Score must be between 0 and 100.")
        return score

    def clean_letter(self):
        letter = self.cleaned_data.get('letter')
        if letter:
            letter = letter.upper()
            valid_letters = ['A+', 'A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D+', 'D', 'D-', 'F']
            if letter not in valid_letters:
                raise forms.ValidationError("Please enter a valid letter grade.")
        return letter

class CourseMaterialForm(forms.ModelForm):
    class Meta:
        model = CourseMaterial
        fields = ['title', 'description', 'file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'file': forms.FileInput(attrs={'class': 'form-control'})
        }

class StudentSubmissionForm(forms.ModelForm):
    class Meta:
        model = StudentSubmission
        fields = ['message', 'file']
        widgets = {
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Add a message (optional)'}),
            'file': forms.FileInput(attrs={'class': 'form-control'})
        }

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ['text', 'file']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Type your message...'}),
            'file': forms.FileInput(attrs={'class': 'form-control'})
        }
