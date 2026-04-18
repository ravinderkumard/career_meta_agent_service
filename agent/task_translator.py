class TaskTranslator:

    def to_execution_query(self, task):
        if task["type"] == "branding":
            return f"Write a LinkedIn post about {task['action']}"

        if task["type"] == "networking":
            return f"Generate outreach messages for {task['action']}"

        if task["type"] == "interview":
            return f"Conduct a mock interview for {task['action']}"

        return task["action"]