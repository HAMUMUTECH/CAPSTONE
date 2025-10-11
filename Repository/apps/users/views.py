from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

from .forms import StudentSignupForm, UserProfileForm
from apps.thesis.models import Major


from apps.core.utils import log_system_activity









@csrf_exempt
def load_majors(request):
    program_id = request.GET.get("program_id")
    if not program_id:
        return JsonResponse({"majors": []})

    majors = Major.objects.filter(program_id=program_id).values("id", "name")

    if not majors.exists():
        # Return N/A if program has no majors
        return JsonResponse({"majors": [{"id": "", "name": "N/A"}]})

    return JsonResponse({"majors": list(majors)})

# signup
def signup_view(request):
    if request.method == "POST":
        form = StudentSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # ✅ Log signup activity
            log_system_activity(user, 'signup', request)
            
            messages.success(
                request,
                "Account request has been sent. Please wait for admin approval before logging in.",
            )
            return redirect("login")
    else:
        form = StudentSignupForm()

    # Check if program==major 
    has_major = False
    try:
        program_field = form.fields.get("program")
        major_field = form.fields.get("major")
        if program_field and major_field:
            has_major = major_field.queryset.exists()
    except Exception:
        pass

    return render(
        request,
        "users/signup.html",
        {"form": form, "has_major": has_major},
    )


#login
def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            user = authenticate(username=username, password=password)

            if user is not None:
                # ✅ Allow admins/superusers to log in immediately
                if user.is_staff or user.is_superuser:
                    login(request, user)
                    return redirect("/admin/")

                # 🚫 Block regular users if not approved
                if hasattr(user, "is_approved") and not user.is_approved:
                    messages.warning(
                        request,
                        "⏳ Your account is still pending admin approval. Please wait before logging in.",
                    )
                    return redirect("login")

                # ✅ Normal approved users
                login(request, user)
                return redirect("home")
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, "users/login.html", {"form": form})



# ✅ PROFILE VIEW
@login_required
def profile_view(request):
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect("profile")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserProfileForm(instance=request.user)

    return render(request, "users/profile.html", {"form": form})
