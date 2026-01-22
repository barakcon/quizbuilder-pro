"""AWS Bedrock implementation of AI provider."""

import json
import logging
import os
import re
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from app.ai.prompts import EDIT_QUIZ_SYSTEM_PROMPT, GENERATE_QUIZ_SYSTEM_PROMPT
from app.models.quiz import Quiz

logger = logging.getLogger(__name__)


class BedrockProvider:
    """AWS Bedrock AI provider using Claude 3.5 Sonnet."""

    def __init__(self) -> None:
        """Initialize Bedrock client."""
        aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
        aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        aws_region = os.getenv("AWS_DEFAULT_REGION", "us-east-2")

        if not aws_access_key or not aws_secret_key:
            logger.error("AWS credentials not configured")
            raise ValueError("AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY must be set")

        try:
            self.client = boto3.client(
                "bedrock-runtime",
                aws_access_key_id=aws_access_key,
                aws_secret_access_key=aws_secret_key,
                aws_session_token=os.getenv("AWS_SESSION_TOKEN"),  # Required for temporary credentials
                region_name=aws_region,
            )
            # Use cross-region inference profile (required for Bedrock)
            self.model = "us.anthropic.claude-3-5-sonnet-20241022-v2:0"
            logger.info("✓ AWS Bedrock initialized (%s)", aws_region)
        except Exception as e:
            logger.error("Failed to initialize Bedrock: %s", str(e))
            raise

        # Pricing per 1K tokens (as of Jan 2026)
        self.input_price_per_1k = 0.003
        self.output_price_per_1k = 0.015

    def clean_json_response(self, raw_response: str) -> str:
        """Extract clean JSON from Claude's response.

        Handles cases where Claude returns markdown code fences or
        conversational text before/after the JSON.

        Args:
            raw_response: Raw response from Claude

        Returns:
            Cleaned JSON string
        """
        # Remove markdown code fences
        cleaned = re.sub(r"```json\s*", "", raw_response)
        cleaned = re.sub(r"```\s*$", "", cleaned)

        # Find first { or [ and last } or ]
        start = min(
            cleaned.find("{") if "{" in cleaned else len(cleaned),
            cleaned.find("[") if "[" in cleaned else len(cleaned),
        )
        end = max(
            cleaned.rfind("}") if "}" in cleaned else -1,
            cleaned.rfind("]") if "]" in cleaned else -1,
        )

        if start < len(cleaned) and end >= 0:
            return cleaned[start : end + 1]

        return cleaned.strip()

    async def generate_quiz(self, prompt: str) -> dict[str, Any]:
        """Generate a new quiz from a natural language prompt.

        Args:
            prompt: User's request for quiz generation

        Returns:
            dict with title, questions, tokens_used, cost_usd

        Raises:
            ValueError: If response is not valid JSON
        """
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4096,
            "system": GENERATE_QUIZ_SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": prompt}],
        }

        try:
            response = self.client.invoke_model(
                modelId=self.model,
                body=json.dumps(request_body),
            )
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "Unknown")
            error_message = e.response.get("Error", {}).get("Message", str(e))
            logger.error("Bedrock API error [%s]: %s", error_code, error_message)
            raise ValueError(f"AWS Bedrock error: {error_code} - {error_message}")
        except Exception as e:
            logger.error("Bedrock error: %s", str(e))
            raise

        response_body = json.loads(response["body"].read())

        # Extract usage metrics
        usage = response_body.get("usage", {})
        input_tokens = usage.get("input_tokens", 0)
        output_tokens = usage.get("output_tokens", 0)
        total_tokens = input_tokens + output_tokens

        # Calculate cost
        cost_usd = (
            (input_tokens / 1000) * self.input_price_per_1k
            + (output_tokens / 1000) * self.output_price_per_1k
        )

        # Extract and parse content
        content_blocks = response_body.get("content", [])
        if not content_blocks:
            raise ValueError("No content in response")

        raw_text = content_blocks[0].get("text", "")
        cleaned_json = self.clean_json_response(raw_text)

        try:
            quiz_data = json.loads(cleaned_json)
        except json.JSONDecodeError as e:
            logger.error("Failed to parse quiz JSON: %s", str(e))
            raise ValueError(f"Invalid JSON in response: {e}")

        return {
            "title": quiz_data.get("title", "Untitled Quiz"),
            "questions": quiz_data.get("questions", []),
            "tokens_used": total_tokens,
            "cost_usd": round(cost_usd, 6),
        }

    async def edit_quiz(
        self, quiz: Quiz, message: str, chat_history: list[dict] | None = None
    ) -> dict[str, Any]:
        """Edit an existing quiz based on user message.

        Args:
            quiz: Current quiz state
            message: User's edit request
            chat_history: Optional recent chat messages (not used in MVP)

        Returns:
            dict with message, commands, tokens_used, cost_usd

        Raises:
            ValueError: If response is not valid JSON
        """
        # Serialize quiz to JSON for context
        quiz_context = json.dumps(
            {
                "id": str(quiz.id),
                "title": quiz.title,
                "questions": [
                    {
                        "id": str(q.id),
                        "text": q.text,
                        "explanation": q.explanation,
                        "answers": [
                            {
                                "id": str(a.id),
                                "text": a.text,
                                "is_correct": a.is_correct,
                            }
                            for a in q.answers
                        ],
                    }
                    for q in quiz.questions
                ],
            },
            indent=2,
        )

        user_content = f"""Current quiz state:
{quiz_context}

User request: {message}"""

        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4096,
            "system": EDIT_QUIZ_SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": user_content}],
        }

        try:
            response = self.client.invoke_model(
                modelId=self.model,
                body=json.dumps(request_body),
            )
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "Unknown")
            error_message = e.response.get("Error", {}).get("Message", str(e))
            logger.error("Bedrock API error [%s]: %s", error_code, error_message)
            raise ValueError(f"AWS Bedrock error: {error_code} - {error_message}")
        except Exception as e:
            logger.error("Bedrock error: %s", str(e))
            raise

        response_body = json.loads(response["body"].read())

        # Extract usage metrics
        usage = response_body.get("usage", {})
        input_tokens = usage.get("input_tokens", 0)
        output_tokens = usage.get("output_tokens", 0)
        total_tokens = input_tokens + output_tokens

        # Calculate cost
        cost_usd = (
            (input_tokens / 1000) * self.input_price_per_1k
            + (output_tokens / 1000) * self.output_price_per_1k
        )

        # Extract and parse content
        content_blocks = response_body.get("content", [])
        if not content_blocks:
            raise ValueError("No content in response")

        raw_text = content_blocks[0].get("text", "")
        cleaned_json = self.clean_json_response(raw_text)

        try:
            edit_data = json.loads(cleaned_json)
        except json.JSONDecodeError as e:
            logger.error("Failed to parse edit JSON: %s", str(e))
            raise ValueError(f"Invalid JSON in response: {e}")

        return {
            "message": edit_data.get("message", "Quiz updated"),
            "commands": edit_data.get("commands", []),
            "tokens_used": total_tokens,
            "cost_usd": round(cost_usd, 6),
        }


# Singleton instance
bedrock_provider = BedrockProvider()
