# apps/messaging/management/commands/check_incoming_emails.py
import imaplib
import email
from email.header import decode_header
from email.utils import parseaddr
from django.core.management.base import BaseCommand
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import EmailMessage
from django.utils import timezone
from apps.messaging.models import EmailRequest
from apps.messaging.utils import run_text_search, format_results_text


def decode_mime_words(s):
    """Decode encoded words in email headers (e.g., UTF-8 subjects)."""
    parts = decode_header(s or "")
    out = []#store decoded parts
    for text, enc in parts:
        if isinstance(text, bytes):
            try:
                out.append(text.decode(enc or 'utf-8', errors='replace'))
            except Exception:
                out.append(text.decode('utf-8', errors='ignore'))
        else:
            out.append(text)
    return "".join(out)


def get_text_from_msg(msg):
    """Extract plain text body from email message."""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            disp = part.get_content_disposition()
            if ctype == 'text/plain' and disp in (None, 'inline'):
                payload = part.get_payload(decode=True)
                if payload:
                    body += payload.decode(part.get_content_charset() or 'utf-8', errors='replace')
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            body = payload.decode(msg.get_content_charset() or 'utf-8', errors='replace')
    return body


class Command(BaseCommand):
    help = "Check IMAP inbox for new requests, process, and reply."

    def handle(self, *args, **options):
        self.stdout.write("Connecting to IMAP...")
        try:
            M = imaplib.IMAP4_SSL(settings.IMAP_HOST, settings.IMAP_PORT)
            M.login(settings.INBOX_EMAIL_ACCOUNT, settings.INBOX_EMAIL_PASSWORD)
            M.select('INBOX')
        except Exception as e:
            self.stderr.write(f"IMAP connection/login failed: {e}")
            return

        # Get unseen (new) messages
        typ, data = M.search(None, '(UNSEEN)')
        email_ids = data[0].split()
        if not email_ids:
            self.stdout.write("No new messages.")
            M.logout()
            return

        User = get_user_model()

        for e_id in email_ids:
            try:
                typ, msg_data = M.fetch(e_id, '(RFC822)')
                raw = msg_data[0][1]
                msg = email.message_from_bytes(raw)
            except Exception as e:
                self.stderr.write(f"Failed to fetch message {e_id}: {e}")
                continue

            subject = decode_mime_words(msg.get('Subject', ''))

            # 🔑 NEW: check both From and Reply-To
            from_addr = parseaddr(msg.get('From'))[1].lower()
            reply_to = parseaddr(msg.get('Reply-To'))[1].lower() if msg.get('Reply-To') else None
            sender_email = reply_to or from_addr  # Prefer Reply-To if available

            self.stdout.write(f"Incoming email from: {from_addr} (reply-to: {reply_to}) → using: {sender_email}")

            body = get_text_from_msg(msg)

            # ✅ Verify user exists
            try:
                user = User.objects.get(email__iexact=sender_email)
                if hasattr(user, "is_approved") and not user.is_approved:
                    self.stdout.write(f"Skipping {sender_email} (not approved).")
                    M.store(e_id, '+FLAGS', '\\Seen')
                    continue
            except User.DoesNotExist:
                registered = [u.email for u in User.objects.all()]
                self.stdout.write(f"Skipping {sender_email} (not a registered user). Registered users: {registered}")
                M.store(e_id, '+FLAGS', '\\Seen') 
                continue

            # Save request in DB
            req = EmailRequest.objects.create(
                user=user,
                subject=(subject or "")[:255],
                body=body or ""
            )

            # Run text search + reply
            try:
                results = run_text_search(req.subject, topn=5)
                reply = format_results_text(results, None)
                req.response_text = reply
                req.status = 'processed'
                req.processed_at = timezone.now()
                req.save()

                # Send response email
                email_out = EmailMessage(
                    subject=f"Re: {subject or 'Your Query'}",
                    body=reply,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[sender_email],
                )
                email_out.send(fail_silently=False)
                req.response_sent = True
                req.save()
                self.stdout.write(f"✅ Processed and replied to {sender_email} (req id {req.pk})")
            except Exception as e:
                req.status = 'failed'
                req.response_text = f"Error: {e}"
                req.save()
                self.stderr.write(f"❌ Failed processing {sender_email}: {e}")

            # Mark as seen
            try:
                M.store(e_id, '+FLAGS', '\\Seen')
            except Exception:
                pass

        M.logout()
        self.stdout.write("Done.")
