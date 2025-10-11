from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied


def check_approval(view_func):#check if approved
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.is_approved:
            messages.error(request, "your account is pending")
            return redirect("home")
        return view_func(request, *args, **kwargs)
    return wrapper



#
def student_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_student():
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper

def staff_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_office_staff():
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return wrapper
