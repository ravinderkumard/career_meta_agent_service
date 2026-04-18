import os

import requests

from agent.feedback_agent import FeedbackAgent
from agent.progress_tracker import ProgressTracker
from agent.strategy_agent import StrategyAgent
from agent.task_translator import TaskTranslator
from memory.redis_store import RedisStore


class CareerMetaAgent:

    def __init__(self):
        self.execution_api = os.getenv("EXECUTION_API", "http://localhost:8001/query")
        self.strategy = StrategyAgent()
        self.feedback = FeedbackAgent()
        self.tracker = ProgressTracker()
        self.memory = RedisStore()
        self.translator = TaskTranslator()

    def handle_request(self, query: str):
        # For user-triggered actions
        plan = self.strategy.create_plan(query)

        results = self.execute_plan(plan)

        feedback = self.feedback.evaluate(results)

        self.tracker.update(feedback)

        return {
            "plan": plan,
            "results": results,
            "feedback": feedback
        }

    def run_weekly_cycle(self):
        state = self.memory.get_state()

        plan = self.strategy.create_weekly_plan(state)

        results = self.execute_plan(plan)

        feedback = self.feedback.evaluate(results)

        self.tracker.update(feedback)

        self.memory.save_week(plan, feedback)

        return {
            "message": "Weekly cycle completed",
            "plan": plan,
            "feedback": feedback
        }

    def execute_plan(self, plan):
        if not isinstance(plan, dict):
            raise ValueError("Plan must be a JSON object.")

        tasks = plan.get("tasks")
        if not isinstance(tasks, list):
            raise ValueError("Plan must include a 'tasks' list.")

        results = []

        for task in tasks:
            query = self.translator.to_execution_query(task)

            try:
                response = requests.post(
                    self.execution_api,
                    json={"query": query},
                    timeout=10
                )

                results.append({
                    "task": task,
                    "status": "completed",
                    "output": response.json()
                })

            except Exception as e:
                results.append({
                    "task": task,
                    "status": "failed",
                    "error": str(e)
                })

        return results
