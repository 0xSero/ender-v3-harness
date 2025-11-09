"""
AI Agent Framework
Provides extensible AI agent that can control the 3D printer using multiple providers.
"""

import os
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import json

# Import AI providers
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

from .gcode_tools import GCodeTools

logger = logging.getLogger(__name__)


class AIProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    def create_message(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]],
                      system: str) -> Dict[str, Any]:
        """Create a message with the AI provider."""
        pass

    @abstractmethod
    def parse_response(self, response: Any) -> tuple[str, List[Dict[str, Any]]]:
        """
        Parse AI response.

        Returns:
            (text_response, tool_calls)
        """
        pass


class AnthropicProvider(AIProvider):
    """Anthropic Claude provider."""

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-5-20250929"):
        if not ANTHROPIC_AVAILABLE:
            raise ImportError("anthropic package not installed")

        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        logger.info(f"Initialized Anthropic provider with model: {model}")

    def create_message(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]],
                      system: str) -> Dict[str, Any]:
        """Create a message using Claude."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            system=system,
            messages=messages,
            tools=tools
        )
        return response

    def parse_response(self, response: Any) -> tuple[str, List[Dict[str, Any]]]:
        """Parse Claude response."""
        text_parts = []
        tool_calls = []

        for block in response.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append({
                    "id": block.id,
                    "name": block.name,
                    "parameters": block.input
                })

        text = "\n".join(text_parts) if text_parts else ""
        return text, tool_calls


class OpenAIProvider(AIProvider):
    """OpenAI provider (also compatible with local models via OpenAI-compatible APIs)."""

    def __init__(self, api_key: str, model: str = "gpt-4-turbo-preview",
                 base_url: Optional[str] = None):
        if not OPENAI_AVAILABLE:
            raise ImportError("openai package not installed")

        client_kwargs = {"api_key": api_key}
        if base_url:
            client_kwargs["base_url"] = base_url
            logger.info(f"Using custom OpenAI-compatible endpoint: {base_url}")

        self.client = openai.OpenAI(**client_kwargs)
        self.model = model
        logger.info(f"Initialized OpenAI provider with model: {model}")

    def create_message(self, messages: List[Dict[str, Any]], tools: List[Dict[str, Any]],
                      system: str) -> Dict[str, Any]:
        """Create a message using OpenAI."""
        # Convert tools to OpenAI format
        openai_tools = [
            {
                "type": "function",
                "function": {
                    "name": tool["name"],
                    "description": tool["description"],
                    "parameters": tool["input_schema"]
                }
            }
            for tool in tools
        ]

        # Add system message to messages
        messages_with_system = [{"role": "system", "content": system}] + messages

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages_with_system,
            tools=openai_tools,
            tool_choice="auto"
        )
        return response

    def parse_response(self, response: Any) -> tuple[str, List[Dict[str, Any]]]:
        """Parse OpenAI response."""
        message = response.choices[0].message
        text = message.content or ""
        tool_calls = []

        if message.tool_calls:
            for tool_call in message.tool_calls:
                tool_calls.append({
                    "id": tool_call.id,
                    "name": tool_call.function.name,
                    "parameters": json.loads(tool_call.function.arguments)
                })

        return text, tool_calls


class PrinterAgent:
    """AI agent that controls the 3D printer."""

    def __init__(self, provider: AIProvider, tools: GCodeTools, system_prompt: str):
        """
        Initialize the printer agent.

        Args:
            provider: AI provider instance
            tools: GCode tools instance
            system_prompt: System prompt for the agent
        """
        self.provider = provider
        self.tools = tools
        self.system_prompt = system_prompt
        self.conversation_history: List[Dict[str, Any]] = []
        self.tool_definitions = tools.get_tool_definitions()

    def send_message(self, user_message: str) -> str:
        """
        Send a message to the agent and get a response.

        Args:
            user_message: User's message/command

        Returns:
            Agent's text response
        """
        logger.info(f"User: {user_message}")

        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Agent loop - may require multiple iterations for tool use
        max_iterations = 10
        iteration = 0

        while iteration < max_iterations:
            iteration += 1
            logger.debug(f"Agent iteration {iteration}")

            # Get AI response
            response = self.provider.create_message(
                messages=self.conversation_history,
                tools=self.tool_definitions,
                system=self.system_prompt
            )

            # Parse response
            text, tool_calls = self.provider.parse_response(response)

            if text:
                logger.info(f"Agent: {text}")

            # If no tool calls, we're done
            if not tool_calls:
                # Add assistant response to history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": text
                })
                return text

            # Execute tool calls
            logger.info(f"Agent requested {len(tool_calls)} tool call(s)")

            # For Anthropic format
            if isinstance(self.provider, AnthropicProvider):
                # Add assistant message with tool uses
                assistant_content = []
                if text:
                    assistant_content.append({"type": "text", "text": text})

                for tool_call in tool_calls:
                    assistant_content.append({
                        "type": "tool_use",
                        "id": tool_call["id"],
                        "name": tool_call["name"],
                        "input": tool_call["parameters"]
                    })

                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_content
                })

                # Execute tools and add results
                tool_results = []
                for tool_call in tool_calls:
                    result = self._execute_tool(tool_call)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_call["id"],
                        "content": json.dumps(result, indent=2)
                    })

                self.conversation_history.append({
                    "role": "user",
                    "content": tool_results
                })

            # For OpenAI format
            elif isinstance(self.provider, OpenAIProvider):
                # Add assistant message
                self.conversation_history.append({
                    "role": "assistant",
                    "content": text,
                    "tool_calls": [
                        {
                            "id": tc["id"],
                            "type": "function",
                            "function": {
                                "name": tc["name"],
                                "arguments": json.dumps(tc["parameters"])
                            }
                        }
                        for tc in tool_calls
                    ]
                })

                # Execute tools and add results
                for tool_call in tool_calls:
                    result = self._execute_tool(tool_call)
                    self.conversation_history.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": json.dumps(result, indent=2)
                    })

        logger.warning("Max iterations reached")
        return "Agent reached maximum iterations. Please try a simpler request."

    def _execute_tool(self, tool_call: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool call.

        Args:
            tool_call: Tool call dictionary with name and parameters

        Returns:
            Tool execution result
        """
        tool_name = tool_call["name"]
        parameters = tool_call["parameters"]

        logger.info(f"Executing tool: {tool_name} with parameters: {parameters}")

        try:
            result = self.tools.execute_tool(tool_name, parameters)
            logger.info(f"Tool result: {result.get('message', result)}")
            return result
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {
                "success": False,
                "error": f"Tool execution failed: {str(e)}"
            }

    def reset_conversation(self):
        """Reset the conversation history."""
        self.conversation_history = []
        logger.info("Conversation history reset")


def create_agent(provider_type: str, api_key: str, model: str,
                tools: GCodeTools, system_prompt: str,
                base_url: Optional[str] = None) -> PrinterAgent:
    """
    Factory function to create a printer agent.

    Args:
        provider_type: "anthropic", "openai", or "custom"
        api_key: API key for the provider
        model: Model name to use
        tools: GCode tools instance
        system_prompt: System prompt for the agent
        base_url: Base URL for custom OpenAI-compatible endpoints

    Returns:
        PrinterAgent instance
    """
    if provider_type == "anthropic":
        if not ANTHROPIC_AVAILABLE:
            raise ImportError("anthropic package not installed. Install with: pip install anthropic")
        provider = AnthropicProvider(api_key, model)
    elif provider_type == "openai":
        if not OPENAI_AVAILABLE:
            raise ImportError("openai package not installed. Install with: pip install openai")
        provider = OpenAIProvider(api_key, model)
    elif provider_type == "custom":
        if not OPENAI_AVAILABLE:
            raise ImportError("openai package required for custom endpoints. Install with: pip install openai")
        if not base_url:
            raise ValueError("base_url required for custom provider")
        provider = OpenAIProvider(api_key, model, base_url)
    else:
        raise ValueError(f"Unknown provider type: {provider_type}")

    return PrinterAgent(provider, tools, system_prompt)
