from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from decouple import config
from celery.schedules import crontab

# set the default Django settings module for the 'celery' program.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", config("DJANGO_SETTINGS_MODULE"))

app = Celery("etims", broker=config("BROKER"))

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
# - namespace='CELERY' means all celery-related configuration keys
#   should have a `CELERY_` prefix.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Load task modules from all registered Django app configs.
app.autodiscover_tasks()


@app.task(priority=3)
def debug_task(self):
    print("Request: {0!r}".format(self.request))
    

app.conf.beat_schedule = {
    # "mark-transaction-as-expired-after-2h-every-beginning-hour": {
    #     "task": "etims.tasks.mark_transaction_as_expired",
    #     "schedule": crontab(hour=0),
    #     'options': {'priority': 2}
    # },
}
app.conf.broker_connection_retry_on_startup = True
app.conf.result_backend = config('CELERY_RESULTS_BACKEND')
