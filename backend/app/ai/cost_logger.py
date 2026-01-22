"""Cost logger for tracking AI API usage and costs."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import UUID


class CostLogger:
    """Logger for AI API costs and token usage."""

    def __init__(self, log_file: str = "logs/ai_costs.jsonl") -> None:
        """Initialize cost logger.

        Args:
            log_file: Path to log file (JSONL format)
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def log_request(
        self,
        *,
        model: str,
        tokens_input: int,
        tokens_output: int,
        cost_usd: float,
        user_message: str,
        quiz_id: UUID | None = None,
        error: str | None = None,
    ) -> None:
        """Log an AI API request.

        Args:
            model: Model identifier
            tokens_input: Input tokens used
            tokens_output: Output tokens used
            cost_usd: Cost in USD
            user_message: User's message/prompt
            quiz_id: Optional quiz ID
            error: Optional error message
        """
        log_entry: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "model": model,
            "tokens": {
                "input": tokens_input,
                "output": tokens_output,
                "total": tokens_input + tokens_output,
            },
            "cost_usd": f"${cost_usd:.6f}",
            "user_message": user_message[:200],  # Truncate long messages
            "quiz_id": str(quiz_id) if quiz_id else None,
            "error": error,
        }

        # Append to JSONL file
        with self.log_file.open("a") as f:
            f.write(json.dumps(log_entry) + "\n")

    def get_total_usage(self) -> dict[str, Any]:
        """Get total usage statistics from logs.

        Returns:
            dict with total_prompts, total_tokens, total_cost_usd
        """
        if not self.log_file.exists():
            return {"total_prompts": 0, "total_tokens": 0, "total_cost_usd": 0.0}

        total_prompts = 0
        total_tokens = 0
        total_cost = 0.0

        with self.log_file.open("r") as f:
            for line in f:
                entry = json.loads(line)
                total_prompts += 1
                total_tokens += entry["tokens"]["total"]
                # Remove $ prefix and convert to float
                cost_str = entry["cost_usd"].replace("$", "")
                total_cost += float(cost_str)

        return {
            "total_prompts": total_prompts,
            "total_tokens": total_tokens,
            "total_cost_usd": round(total_cost, 6),
        }


# Singleton instance
cost_logger = CostLogger()
