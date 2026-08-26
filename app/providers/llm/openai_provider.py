from typing import Dict, Any, Optional
from app.core.exceptions import LLMServiceException
from app.core.logging import get_logger
import httpx

logger = get_logger(__name__)


class OpenAIProvider:
    """OpenAI LLM provider for AI-assisted analysis."""
    
    def __init__(self, api_key: str, model: str = "gpt-4"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.openai.com/v1"
    
    async def generate_completion(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """
        Generate completion using OpenAI API.
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                result = response.json()
                return result["choices"][0]["message"]["content"]
                
        except httpx.HTTPError as e:
            logger.error(f"OpenAI API request failed: {str(e)}")
            raise LLMServiceException(f"LLM API request failed: {str(e)}")
        except Exception as e:
            logger.error(f"OpenAI completion generation failed: {str(e)}")
            raise LLMServiceException(f"Failed to generate completion: {str(e)}")
    
    async def generate_structured_completion(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        response_format: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Generate structured completion using OpenAI API with JSON mode.
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            payload = {
                "model": self.model,
                "messages": messages,
                "response_format": {"type": "json_object"} if response_format else None,
                "temperature": 0.3,
                "max_tokens": 1500
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                
                import json
                return json.loads(content)
                
        except httpx.HTTPError as e:
            logger.error(f"OpenAI API request failed: {str(e)}")
            raise LLMServiceException(f"LLM API request failed: {str(e)}")
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {str(e)}")
            raise LLMServiceException(f"Failed to parse LLM response: {str(e)}")
        except Exception as e:
            logger.error(f"Structured completion generation failed: {str(e)}")
            raise LLMServiceException(f"Failed to generate structured completion: {str(e)}")
