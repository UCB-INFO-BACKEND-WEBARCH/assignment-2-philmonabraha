import logging
import time

logger = logging.getLogger(__name__)


def send_due_soon_notification(task_title):
    time.sleep(5)
    logger.warning("Reminder: Task '%s' is due soon!", task_title)
