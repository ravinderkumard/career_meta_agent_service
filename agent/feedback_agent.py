class FeedbackAgent:

    def evaluate(self, results):
        score = 0

        for r in results:
            if r["status"] == "completed":
                score += 1

        return {
            "score": score,
            "max_score": len(results),
            "insight": "Execution quality basic"
        }