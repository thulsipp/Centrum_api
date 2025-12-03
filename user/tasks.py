from celery import shared_task
from celery.utils.log import get_task_logger
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags

logger = get_task_logger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_repeated_mail(self, user_email, username, attempt=1):
    """Send 3 emails with 5 minutes gap."""

    try:
        subject = f"Login Notification #{attempt}"

        context = {
            'username': username,
            'attempt': attempt,
        }

        # Load HTML template
        html_content = render_to_string("emails/login_alert.html", context)
        text_content = strip_tags(html_content)

        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            to=[user_email],
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send()

        logger.info(f"Email {attempt} sent to {user_email}")

        # Schedule next email (max 3 attempts)
        if attempt < 3:
            send_repeated_mail.apply_async(
                args=[user_email, username, attempt + 1],
                countdown=300  # 5 minutes gap
            )

    except Exception as exc:
        logger.error(f"Error sending email to {user_email}: {exc}")
        raise self.retry(exc=exc)

    return f"Email {attempt} sent to {user_email}"

