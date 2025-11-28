import os
from celery import Celery

# Set default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Centrum.settings')

# Create Celery app instance
app = Celery('Centrum')

# Load settings from Django settings, using CELERY namespace
app.config_from_object('django.conf:settings', namespace='CELERY')

# Automatically discover tasks from all installed apps
app.autodiscover_tasks()

# Optional: simple debug task to test Celery
@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
