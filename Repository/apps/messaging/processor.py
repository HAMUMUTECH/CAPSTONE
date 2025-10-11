from django.core.mail import send_mail
from django.conf import settings
from .utils import run_text_search, format_results_text
from apps.users.models import User

def process_incoming_email(sender, subject, body, request=None):
    try:
        user = User.objects.get(email=sender, is_active=True)
    except User.DoesNotExist:
        print(f"Skipping {sender} (not a registered user).")
        return

    query = subject.strip() or body.strip()
    if not query:
        return

    results = run_text_search(query, topn=5)
    response_text = format_results_text(results, request=request)

    send_mail(
        subject=f"Related theses for '{query}'",
        message=response_text,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[sender],
        fail_silently=False,
    )

    print(f"Sent results to {sender}")
