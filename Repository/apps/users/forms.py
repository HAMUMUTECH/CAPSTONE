from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.core.exceptions import ValidationError
from .models import User
from apps.thesis.models import Program, Major


class StudentSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    program = forms.ModelChoiceField(
        queryset=Program.objects.all(),
        required=False,
        empty_label="Select Program",
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 rounded-lg text-black focus:outline-none focus:ring-2 focus:ring-yellow-300'
        })
    )
    major = forms.ModelChoiceField(
        queryset=Major.objects.all(),
        required=False,
        empty_label="Select Major",
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 rounded-lg text-black focus:outline-none focus:ring-2 focus:ring-yellow-300'
        })
    )

    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'first_name',
            'middle_name',
            'last_name',
            'student_id',
            'program',
            'major',
            'password1',
            'password2',
        )

    def clean(self):
        cleaned_data = super().clean()
        program = cleaned_data.get("program")
        major = cleaned_data.get("major")

        # ✅ If program has NO majors but user still picked one
        if program and not program.majors.exists() and major:
            self.add_error("major", "Invalid: the selected program has no majors.")
        
        # ✅ If program has majors but user didn’t pick one (optional rule)
        if program and program.majors.exists() and not major:
            self.add_error("major", "Please select a major for this program.")
        
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_active = True  # account is active but not approved
        user.is_approved = False
        user.program = self.cleaned_data.get('program')
        user.major = self.cleaned_data.get('major')
        if commit:
            user.save()
        return user


class CustomLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        if not user.is_approved:
            raise ValidationError(
                "Your account is pending approval by the admin.",
                code='inactive',
            )


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'first_name',
            'middle_name',
            'last_name',
            'student_id',
            'profile_photo',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # student_id cannot be edited
        self.fields['student_id'].widget.attrs['readonly'] = True
