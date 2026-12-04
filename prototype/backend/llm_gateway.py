import json
import os
import time
from pathlib import Path
import httpx
from dotenv import load_dotenv

# Provider presets; custom accepts any OpenAI-compatible service.
PRESETS = {
    'openai': ('https://api.openai.com/v1', ''),
    'deepseek': ('https://api.deepseek.com/v1', 'deepseek-chat'),
    'custom': ('', ''),
}

class LLMGateway:
    def __init__(self):
        load_dotenv(Path(__file__).with_name('.env'))
        self.provider = os.getenv('LLM_PROVIDER', 'custom').lower()
        base, model = PRESETS.get(self.provider, ('', ''))
        self.base_url = (os.getenv('LLM_BASE_URL') or base).rstrip('/')
        self.model = os.getenv('LLM_MODEL') or model
        self.key = os.getenv('LLM_API_KEY', '').strip()
        self.timeout = float(os.getenv('LLM_TIMEOUT', '40'))
        self.last_error = None
        self.first_text_seconds = None
        self.duration_seconds = None

    @property
    def enabled(self):
        return bool(self.key and self.base_url and self.model)

    def status(self):
        return {'provider': self.provider, 'model': self.model or None,
                'enabled': self.enabled, 'last_error': self.last_error}

    def chat(self, messages, temperature=0.7, max_tokens=600, timeout=None):
        # Capture actual first content delta from the upstream SSE response.
        self.last_error = None
        self.first_text_seconds = None
        start = time.perf_counter()
        try:
            if not self.enabled:
                self.last_error = '模型未配置'
                return None
            payload = {'model': self.model, 'messages': messages,
                       'temperature': temperature, 'max_tokens': max_tokens,
                       'stream': True}
            parts = []
            with httpx.stream('POST', self.base_url + '/chat/completions',
                              headers={'Authorization': 'Bearer ' + self.key,
                                       'Accept': 'text/event-stream'},
                              json=payload, timeout=timeout or self.timeout) as response:
                response.raise_for_status()
                if 'text/event-stream' not in response.headers.get('content-type', ''):
                    # Compatible servers sometimes return ordinary JSON.
                    data = json.loads(response.read())
                    answer = data['choices'][0]['message']['content']
                    if not isinstance(answer, str) or not answer.strip():
                        raise ValueError('empty response')
                    return answer
                for line in response.iter_lines():
                    if not line.startswith('data:'):
                        continue
                    raw = line[5:].strip()
                    if raw == '[DONE]':
                        break
                    event = json.loads(raw)
                    if event.get('error'):
                        raise ValueError('provider returned error')
                    for choice in event.get('choices', []):
                        piece = choice.get('delta', {}).get('content')
                        if isinstance(piece, str) and piece:
                            if self.first_text_seconds is None:
                                self.first_text_seconds = time.perf_counter() - start
                            parts.append(piece)
            reply = ''.join(parts).strip()
            if not reply:
                self.last_error = '模型返回空文本'
                return None
            return reply
        except httpx.HTTPStatusError as exc:
            self.last_error = f'上游 HTTP {exc.response.status_code}'
        except httpx.TimeoutException:
            self.last_error = '上游请求超时'
        except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError) as exc:
            self.last_error = '上游连接或响应异常：' + type(exc).__name__
        finally:
            self.duration_seconds = time.perf_counter() - start
        return None
