from django import forms
from .models import EmailRequest

class EmailRequestForm(forms.ModelForm):
    class Meta:
        model = EmailRequest
        fields = ['subject', 'body']
        widgets = {
            'subject': forms.TextInput(attrs={'placeholder': 'Title or keywords', 'class':'w-full px-3 py-2 rounded'}),
            'body': forms.Textarea(attrs={'placeholder': 'Optional message', 'rows':4, 'class':'w-full px-3 py-2 rounded'}),
        }
