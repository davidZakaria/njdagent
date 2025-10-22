"""
LLM client with support for multiple providers (OpenAI, Anthropic)
"""
import os
from typing import List, Dict, Any, Optional, Literal
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.language_models.chat_models import BaseChatModel
from config import settings
import logging

logger = logging.getLogger(__name__)


class LLMClient:
    """
    Unified interface for multiple LLM providers with fallback support
    """
    
    def __init__(
        self, 
        primary_provider: str = None,
        fallback_provider: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ):
        self.primary_provider = primary_provider or settings.primary_llm
        self.fallback_provider = fallback_provider
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Initialize LLM clients
        self.primary_llm = self._initialize_llm(self.primary_provider)
        self.fallback_llm = None
        if self.fallback_provider:
            self.fallback_llm = self._initialize_llm(self.fallback_provider)
    
    def _initialize_llm(self, provider: str) -> BaseChatModel:
        """Initialize LLM based on provider"""
        if provider == "openai":
            return ChatOpenAI(
                model="gpt-3.5-turbo",  # Using available model
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                openai_api_key=settings.openai_api_key
            )
        elif provider == "anthropic":
            return ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                anthropic_api_key=settings.anthropic_api_key
            )
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def chat(
        self, 
        messages: List[Dict[str, str]], 
        system_prompt: Optional[str] = None,
        use_fallback: bool = False
    ) -> str:
        """
        Send chat messages and get response
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            system_prompt: Optional system prompt
            use_fallback: Whether to use fallback provider
        
        Returns:
            Response content as string
        """
        llm = self.fallback_llm if use_fallback and self.fallback_llm else self.primary_llm
        
        # Convert messages to LangChain format
        lc_messages = []
        
        if system_prompt:
            lc_messages.append(SystemMessage(content=system_prompt))
        
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                lc_messages.append(SystemMessage(content=content))
            elif role == "assistant" or role == "ai":
                lc_messages.append(AIMessage(content=content))
            else:  # user, human, or default
                lc_messages.append(HumanMessage(content=content))
        
        try:
            response = llm.invoke(lc_messages)
            return response.content
        except Exception as e:
            logger.error(f"Error calling {llm.__class__.__name__}: {e}")
            
            # Try fallback if available and not already using it
            if not use_fallback and self.fallback_llm:
                logger.info(f"Attempting fallback to {self.fallback_provider}")
                return self.chat(messages, system_prompt, use_fallback=True)
            
            raise
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Simple text generation
        
        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt
            temperature: Override temperature
            max_tokens: Override max tokens
        
        Returns:
            Generated text
        """
        # Temporarily override settings if provided
        if temperature is not None:
            old_temp = self.primary_llm.temperature
            self.primary_llm.temperature = temperature
        
        if max_tokens is not None:
            old_max_tokens = self.primary_llm.max_tokens
            self.primary_llm.max_tokens = max_tokens
        
        try:
            messages = [{"role": "user", "content": prompt}]
            response = self.chat(messages, system_prompt)
            return response
        finally:
            # Restore original settings
            if temperature is not None:
                self.primary_llm.temperature = old_temp
            if max_tokens is not None:
                self.primary_llm.max_tokens = old_max_tokens
    
    def generate_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: List[Any],
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate response with tool/function calling support
        
        Args:
            messages: Conversation messages
            tools: List of tool definitions
            system_prompt: Optional system prompt
        
        Returns:
            Dict with 'content' and optional 'tool_calls'
        """
        # Bind tools to the LLM
        llm_with_tools = self.primary_llm.bind_tools(tools)
        
        # Convert messages
        lc_messages = []
        if system_prompt:
            lc_messages.append(SystemMessage(content=system_prompt))
        
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                lc_messages.append(SystemMessage(content=content))
            elif role == "assistant" or role == "ai":
                lc_messages.append(AIMessage(content=content))
            else:
                lc_messages.append(HumanMessage(content=content))
        
        try:
            response = llm_with_tools.invoke(lc_messages)
            
            result = {
                "content": response.content,
                "tool_calls": []
            }
            
            # Extract tool calls if present
            if hasattr(response, 'tool_calls') and response.tool_calls:
                result["tool_calls"] = response.tool_calls
            
            return result
            
        except Exception as e:
            logger.error(f"Error in generate_with_tools: {e}")
            raise
    
    def extract_structured_data(
        self,
        text: str,
        schema: Dict[str, Any],
        instruction: str = "Extract the following information:"
    ) -> Dict[str, Any]:
        """
        Extract structured data from text using the LLM
        
        Args:
            text: Text to extract from
            schema: JSON schema of expected output
            instruction: Instruction for extraction
        
        Returns:
            Extracted structured data
        """
        import json
        
        prompt = f"""{instruction}

Text to analyze:
{text}

Expected output schema:
{json.dumps(schema, indent=2)}

Return only valid JSON matching the schema, no additional text.
"""
        
        response = self.generate(prompt, temperature=0.1)
        
        # Try to parse JSON from response
        try:
            # Sometimes LLMs wrap JSON in markdown code blocks
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]
            
            return json.loads(response.strip())
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            logger.error(f"Response was: {response}")
            return {}


# Global LLM client instance
llm_client = LLMClient()

