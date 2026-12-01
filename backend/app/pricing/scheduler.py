"""Starts the daily price job inside the API process (C4 model, section 2; TD-1)."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import Settings
from app.pricing.job import run_once

JOB_ID = "daily-price-job"


def create_scheduler(settings: Settings) -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone=settings.price_job_timezone)
    scheduler.add_job(
        run_once,
        CronTrigger(hour=settings.price_job_hour, minute=0, timezone=settings.price_job_timezone),
        id=JOB_ID,
        max_instances=1,
        coalesce=True,
        misfire_grace_time=3600,
    )
    return scheduler
