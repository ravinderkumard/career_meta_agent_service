import json

import openai

SYSTEM_PROMPT = """
You are a Career Strategy Agent helping a Principal Engineer become VP Engineering.

Generate a weekly execution plan.

Focus on:
- leadership
- branding
- networking
- interview readiness

Return JSON:
{
  "week_focus": "",
  "tasks": [
    {"type": "branding", "action": ""},
    {"type": "networking", "action": ""}
  ]
}
"""

class StrategyAgent:

    def create_plan(self, query: str):
        return self._call_llm(query)

    def create_weekly_plan(self, state):
        return self._call_llm(f"State: {state}")

    def _call_llm(self, input_text):
        response = openai.ChatCompletion.create(
            model="gpt-4.1-nano",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": input_text}
            ]
        )

        content = response.choices[0].message["content"]
        return self._parse_plan(content)

    def _parse_plan(self, content):
        if isinstance(content, dict):
            return content

        if not isinstance(content, str):
            raise ValueError("Strategy agent returned an unsupported response type.")

        cleaned = content.strip()

        if cleaned.startswith("```"):
            lines = cleaned.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            cleaned = "\n".join(lines).strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Strategy agent returned invalid JSON: {cleaned}") from exc
