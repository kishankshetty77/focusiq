from datetime import datetime, date, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))

class Task:
    def __init__(self, name, deadline, estimate, tags=""):
        self.id = None
        self.name = name
        self.deadline = deadline
        self.estimate = estimate
        self.tags = tags
        self.done = False
        self.created_at = datetime.now().strftime("%Y-%m-%d")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "deadline": self.deadline,
            "estimate": self.estimate,
            "tags": self.tags,
            "done": self.done,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data):
        task = cls(
            data["name"],
            data["deadline"],
            data["estimate"],
            data.get("tags", "")
        )
        task.id = data.get("id")
        task.done = data.get("done", False)
        task.created_at = data.get("created_at", "")
        return task

    def days_until_deadline(self):
        if not self.deadline:
            return None
        try:
            d = datetime.strptime(self.deadline, "%Y-%m-%d").date()
        except ValueError:
            return None
        return (d - date.today()).days

    def priority(self):
        days = self.days_until_deadline()
        if self.done:
            return ("done", "Done")
        if days is None:
            return ("none", "No date")
        if days < 0:
            return ("overdue", f"Overdue by {-days}d")
        if days == 0:
            return ("today", "Due today")
        if days <= 3:
            return ("soon", f"Due in {days}d")
            return (d - datetime.now(IST).date()).days