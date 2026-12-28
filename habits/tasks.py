from celery import shared_task
from django.utils import timezone

from .models import Habit
from .services import send_telegram_message


@shared_task
def send_habit_reminders():
    now = timezone.localtime()
    current_time = now.time().replace(second=0, microsecond=0)

    habits = Habit.objects.filter(
        user__telegram_chat_id__isnull=False,
        time__hour=current_time.hour,
        time__minute=current_time.minute,
    ).exclude(user__telegram_chat_id="")

    for habit in habits:
        text = f"Напоминание: {habit.action} в {habit.place} в {habit.time.strftime('%H:%M')}"
        send_telegram_message(habit.user.telegram_chat_id, text)
