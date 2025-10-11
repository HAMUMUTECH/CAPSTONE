from time import timezone
from django.shortcuts import render
# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage
from .forms import EmailRequestForm
from .models import EmailRequest
from .utils import run_text_search, format_results_text  # we'll create these helpers

@login_required
def send_request_view(request):
    if request.method == 'POST':
        form = EmailRequestForm(request.POST)
        if form.is_valid():
            req = form.save(commit=False)
            req.user = request.user
            req.save()

            # Option A: Immediately process and reply by email
            results = run_text_search(req.subject)  # returns list of (thesis,score)
            reply = format_results_text(results, request)  # builds a plain text reply
            req.response_text = reply
            req.status = 'processed'
            req.processed_at = timezone.now()
            req.save()

            # send email to user as response
            email = EmailMessage(
                subject=f"Search results for: {req.subject}",
                body=reply,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[request.user.email],
            )
            # include reply-to header so user sees source
            email.send(fail_silently=True)
            req.response_sent = True
            req.save()

            messages.success(request, "Your request was processed — results were emailed to you.")
            return redirect('messaging:request_list')
    else:
        form = EmailRequestForm()
    return render(request, 'messaging/send_request.html', {'form': form})

@login_required
def request_list_view(request):
    qs = EmailRequest.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'messaging/request_list.html', {'requests': qs})
