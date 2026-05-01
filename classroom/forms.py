from django import forms
from .models import Classroom, Material, Announcement, Assignment, Submission, Comment

class ClassroomForm(forms.ModelForm):
    class Meta:
        model = Classroom
        fields = ['name', 'subject', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

class JoinClassroomForm(forms.Form):
    class_code = forms.CharField(
        max_length=8,
        widget=forms.TextInput(attrs={'placeholder': 'Enter class code (e.g. AB12CD34)'}),
        label='Class Code'
    )

class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['title', 'description', 'material_type', 'file', 'url']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'content', 'is_pinned']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }

class AssignmentForm(forms.ModelForm):
    due_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M']
    )

    class Meta:
        model = Assignment
        fields = ['title', 'description', 'due_date', 'total_marks', 'status', 'attachment']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['content', 'file']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Write your answer here...'}),
        }

class GradeSubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['marks', 'feedback']
        widgets = {
            'feedback': forms.Textarea(attrs={'rows': 3}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Add a comment...'}),
        }
        labels = {'content': ''}
