"""Per-user daily cap on AI calls so one account cannot run up the provider bill."""
import os
from datetime import datetime, timedelta

from ..models import Interaction


def over_quota(user):
    limit = int(os.getenv("AI_DAILY_LIMIT", "100"))
    since = datetime.utcnow() - timedelta(hours=24)
    used = Interaction.query.filter(Interaction.user_id == user.id, Interaction.used_llm.is_(True), Interaction.created_at >= since).count()
    return used >= limit
