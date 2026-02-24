"""
OpenClaw LLM Client.
Handles communication with OpenClaw LLM (local or API).
"""

import json
import logging
from typing import Optional, Dict, Any
import aiohttp
import asyncio
from app.core.config import get_settings

logger = logging.getLogger(__name__)


class OpenClawClient:
    """Client for interacting with OpenClaw LLM."""
    
    def __init__(self):
        """Initialize the OpenClaw client with settings."""
        self.settings = get_settings()
        self.base_url = self.settings.openclaw_base_url
        self.api_key = self.settings.openclaw_api_key
        self.model_name = self.settings.model_name
        self.max_tokens = self.settings.max_tokens
        self.temperature = self.settings.temperature
        
        # Retry configuration
        self.max_retries = 3
        self.retry_delay = 2  # seconds
        self.timeout = 120  # seconds
    
    async def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate text using OpenClaw LLM.
        
        Args:
            prompt: The user prompt
            max_tokens: Maximum tokens to generate (overrides default)
            temperature: Temperature for generation (overrides default)
            system_prompt: Optional system prompt for context
            
        Returns:
            str: Generated text response
            
        Raises:
            Exception: If generation fails after retries
        """
        max_tokens = max_tokens or self.max_tokens
        temperature = temperature or self.temperature
        
        # Detect API format (OpenAI-compatible vs Ollama)
        is_openai_format = "openai" in self.base_url.lower() or "groq" in self.base_url.lower()
        
        # Prepare request payload based on API format
        if is_openai_format:
            # OpenAI/Groq format
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": self.model_name,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature
            }
        else:
            # Ollama format
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            payload = {
                "model": self.model_name,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature
                }
            }
        
        # Add API key if available
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        # Retry logic
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Sending request to OpenClaw (attempt {attempt + 1}/{self.max_retries})")
                
                async with aiohttp.ClientSession() as session:
                    async with session.post(
                        self.base_url,
                        json=payload,
                        headers=headers,
                        timeout=aiohttp.ClientTimeout(total=self.timeout)
                    ) as response:
                        
                        if response.status == 200:
                            result = await response.json()
                            
                            # Extract text based on API format
                            if is_openai_format:
                                # OpenAI/Groq format: extract from choices
                                generated_text = result.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                            else:
                                # Ollama format: extract from response field
                                generated_text = result.get("response", "").strip()
                            
                            if not generated_text:
                                logger.warning("OpenClaw returned empty response")
                                raise ValueError("Empty response from OpenClaw")
                            
                            logger.info("Successfully received response from OpenClaw")
                            return generated_text
                        else:
                            error_text = await response.text()
                            logger.error(f"OpenClaw API error: {response.status} - {error_text}")
                            raise Exception(f"OpenClaw API error: {response.status}")
                            
            except asyncio.TimeoutError:
                logger.warning(f"Request timeout (attempt {attempt + 1}/{self.max_retries})")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
                else:
                    raise Exception("OpenClaw request timed out after retries")
                    
            except Exception as e:
                logger.error(f"Error communicating with OpenClaw: {str(e)}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
                else:
                    raise Exception(f"Failed to communicate with OpenClaw: {str(e)}")
        
        raise Exception("Failed to generate response from OpenClaw")
    
    async def check_health(self) -> bool:
        """
        Check if OpenClaw service is healthy and reachable.
        
        Returns:
            bool: True if service is healthy, False otherwise
        """
        try:
            # Detect API format
            is_openai_format = "openai" in self.base_url.lower() or "groq" in self.base_url.lower()
            
            # Prepare test payload based on format
            if is_openai_format:
                payload = {
                    "model": self.model_name,
                    "messages": [{"role": "user", "content": "Hi"}],
                    "max_tokens": 10
                }
            else:
                payload = {
                    "model": self.model_name,
                    "prompt": "Hello",
                    "stream": False,
                    "options": {"num_predict": 10}
                }
            
            headers = {"Content-Type": "application/json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.base_url,
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    return response.status == 200
        except Exception as e:
            logger.error(f"Health check failed: {str(e)}")
            return False


# Global client instance
_client: Optional[OpenClawClient] = None


def get_openclaw_client() -> OpenClawClient:
    """
    Get or create the global OpenClaw client instance.
    
    Returns:
        OpenClawClient: The OpenClaw client
    """
    global _client
    if _client is None:
        _client = OpenClawClient()
    return _client
