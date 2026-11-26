import json
import logging
import re
from typing import Dict, Any, Optional, List, Union
import httpx
from app.config import settings

logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    """Custom exception for LLM and Ollama connection errors."""
    pass


class OllamaLLMService:
    """
    Centralized singleton LLM service connecting to local Ollama.
    All agents and pipelines must route through this service.
    """
    _instance: Optional["OllamaLLMService"] = None

    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        self.model = settings.OLLAMA_MODEL
        self.timeout = settings.OLLAMA_TIMEOUT_SECONDS

    @classmethod
    def get_instance(cls) -> "OllamaLLMService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _get_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(timeout=self.timeout)

    async def check_health(self) -> Dict[str, Any]:
        """Verify Ollama is reachable and the required Qwen model is available."""
        try:
            async with self._get_client() as client:
                resp = await client.get(f"{self.base_url}/api/tags", timeout=5.0)
            if resp.status_code != 200:
                return {
                    "status": "error",
                    "available": False,
                    "error": f"Ollama HTTP server returned status code {resp.status_code}."
                }
            data = resp.json()
            models = [m.get("name") for m in data.get("models", [])]
            model_present = any(self.model in m for m in models)
            return {
                "status": "ok" if model_present else "warning",
                "available": True,
                "model_present": model_present,
                "target_model": self.model,
                "installed_models": models,
                "base_url": self.base_url
            }
        except httpx.ConnectError:
            return {
                "status": "error",
                "available": False,
                "error": f"Ollama is not running at {self.base_url}. Start Ollama ('ollama serve') and try again."
            }
        except Exception as e:
            return {
                "status": "error",
                "available": False,
                "error": f"Failed to connect to Ollama: {str(e)}"
            }

    async def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: Optional[int] = None,
        response_format: Optional[str] = None
    ) -> str:
        """Generate text completion using local Qwen model."""
        payload: Dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_ctx": 4096,
            }
        }
        if system_prompt:
            payload["system"] = system_prompt
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens
        if response_format:
            payload["format"] = response_format

        try:
            async with self._get_client() as client:
                resp = await client.post(f"{self.base_url}/api/generate", json=payload)
            if resp.status_code != 200:
                raise LLMServiceError(f"Ollama API returned HTTP {resp.status_code}: {resp.text}")
            result = resp.json()
            return result.get("response", "").strip()
        except httpx.ConnectError:
            raise LLMServiceError(f"Ollama is not running at {self.base_url}. Start Ollama and verify '{self.model}' is installed.")
        except httpx.TimeoutException:
            raise LLMServiceError(f"Ollama request timed out after {self.timeout}s.")
        except Exception as e:
            if isinstance(e, LLMServiceError):
                raise
            raise LLMServiceError(f"Error communicating with local Qwen model: {str(e)}")

    async def generate_chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate conversational chat response using local Qwen model via Ollama /api/chat.
        Preserves multi-turn conversation history natively.
        """
        ollama_messages = []
        if system_prompt:
            ollama_messages.append({"role": "system", "content": system_prompt})
        ollama_messages.extend(messages)

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": ollama_messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            }
        }
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens

        try:
            async with self._get_client() as client:
                resp = await client.post(f"{self.base_url}/api/chat", json=payload)
            if resp.status_code != 200:
                raise LLMServiceError(f"Ollama chat API returned HTTP {resp.status_code}: {resp.text}")
            result = resp.json()
            return result.get("message", {}).get("content", "").strip()
        except Exception as e:
            logger.warning(f"Ollama native /api/chat failed, falling back to generate_text: {e}")
            history_prompt = "\n".join(f"{m['role'].capitalize()}: {m['content']}" for m in messages)
            return await self.generate_text(history_prompt, system_prompt=system_prompt, temperature=temperature)

    def _parse_json_candidates(
        self,
        raw_response: str,
        expected_keys: Optional[List[str]] = None
    ) -> Optional[Union[Dict, List]]:
        """Attempt direct, fenced, bracketed, and truncated-object recovery JSON parsing."""
        if not raw_response:
            return None

        # 1. Direct parse
        try:
            parsed = json.loads(raw_response)
            if self._validate_keys(parsed, expected_keys):
                return parsed
        except json.JSONDecodeError:
            pass

        # 2. Markdown code blocks
        json_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", raw_response)
        if json_match:
            clean_str = json_match.group(1).strip()
            try:
                parsed = json.loads(clean_str)
                if self._validate_keys(parsed, expected_keys):
                    return parsed
            except json.JSONDecodeError:
                pass

        # 3. Outermost curly braces
        curly_match = re.search(r"(\{[\s\S]*\})", raw_response)
        if curly_match:
            try:
                parsed = json.loads(curly_match.group(1).strip())
                if self._validate_keys(parsed, expected_keys):
                    return parsed
            except json.JSONDecodeError:
                pass

        # 4. Outermost square brackets
        bracket_match = re.search(r"(\[[\s\S]*\])", raw_response)
        if bracket_match:
            try:
                parsed = json.loads(bracket_match.group(1).strip())
                if self._validate_keys(parsed, expected_keys):
                    return parsed
            except json.JSONDecodeError:
                pass

        # 5. Truncated array / object recovery: salvage complete JSON objects inside raw_response
        salvaged = self._salvage_complete_objects(raw_response)
        if salvaged:
            if expected_keys and "requirements" in expected_keys:
                return {"requirements": salvaged}
            if len(salvaged) == 1 and self._validate_keys(salvaged[0], expected_keys):
                return salvaged[0]
            return salvaged

        return None

    def _salvage_complete_objects(self, raw: str) -> List[Dict[str, Any]]:
        """Extract complete balanced {...} JSON objects from truncated LLM output."""
        recovered: List[Dict[str, Any]] = []
        depth = 0
        start = -1
        in_str = False
        escape = False

        # Skip outermost wrapper '{' if response starts with {"requirements": [ ...
        scan_start = 0
        req_key_match = re.search(r'"requirements"\s*:\s*\[', raw)
        if req_key_match:
            scan_start = req_key_match.end()

        for i in range(scan_start, len(raw)):
            ch = raw[i]
            if escape:
                escape = False
                continue
            if ch == "\\" and in_str:
                escape = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if in_str:
                continue
            if ch == "{":
                if depth == 0:
                    start = i
                depth += 1
            elif ch == "}" and depth > 0:
                depth -= 1
                if depth == 0 and start != -1:
                    candidate = raw[start:i + 1]
                    try:
                        obj = json.loads(candidate)
                        if isinstance(obj, dict) and ("statement" in obj or "title" in obj):
                            recovered.append(obj)
                    except json.JSONDecodeError:
                        pass
                    start = -1
        return recovered

    async def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        expected_keys: Optional[List[str]] = None,
        fallback: Optional[Union[Dict, List]] = None,
        max_tokens: Optional[int] = None,
        retries: int = 1
    ) -> Union[Dict, List]:
        """
        Generate structured JSON output from Qwen with native JSON mode,
        robust parsing, truncated-array recovery, and retry handling.
        """
        augmented_system = (
            (system_prompt + "\n\n" if system_prompt else "") +
            "CRITICAL: Output ONLY valid raw JSON. Do not include introductory text or markdown codeblocks."
        )

        last_raw = ""
        for attempt in range(retries + 1):
            attempt_prompt = prompt if attempt == 0 else (
                f"{prompt}\n\nREMINDER: Your previous output was malformed. Return strictly valid JSON only."
            )
            try:
                last_raw = await self.generate_text(
                    attempt_prompt,
                    system_prompt=augmented_system,
                    temperature=0.05 if attempt > 0 else 0.1,
                    max_tokens=max_tokens,
                    response_format="json"
                )
            except LLMServiceError:
                raise

            parsed = self._parse_json_candidates(last_raw, expected_keys=expected_keys)
            if parsed is not None:
                return parsed

        logger.warning(f"Could not parse structured JSON from Qwen response after retries: {last_raw[:300]}")
        if fallback is not None:
            return fallback

        return {"error": "Failed to parse structured JSON from LLM", "raw": last_raw}

    def _validate_keys(self, obj: Any, expected_keys: Optional[List[str]]) -> bool:
        if not expected_keys:
            return True
        if isinstance(obj, dict):
            return any(k in obj for k in expected_keys)
        if isinstance(obj, list):
            if not obj:
                return False
            first = obj[0]
            return isinstance(first, dict) and any(k in first for k in expected_keys)
        return False


# Global accessor
llm_service = OllamaLLMService.get_instance()
