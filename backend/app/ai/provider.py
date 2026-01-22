"""AI provider protocol for quiz generation and editing."""

from typing import Any, Protocol

from app.models.quiz import Quiz


class AIProvider(Protocol):
    """Protocol for AI providers that can generate and edit quizzes."""

    async def generate_quiz(self, prompt: str) -> dict[str, Any]:
        """Generate a new quiz from a natural language prompt.

        Args:
            prompt: User's request for quiz generation

        Returns:
            dict with keys:
                - title: str
                - questions: list[dict]
                - tokens_used: int
                - cost_usd: float
        """
        ...

    async def edit_quiz(
        self, quiz: Quiz, message: str, chat_history: list[dict] | None = None
    ) -> dict[str, Any]:
        """Edit an existing quiz based on user message.

        Args:
            quiz: Current quiz state
            message: User's edit request
            chat_history: Optional recent chat messages for context

        Returns:
            dict with keys:
                - message: str (AI response)
                - commands: list[dict] (commands to execute)
                - tokens_used: int
                - cost_usd: float
        """
        ...
