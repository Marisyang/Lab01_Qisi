from pathlib import Path
from threading import Lock
from types import SimpleNamespace
from time import perf_counter
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from llm_gateway import LLMGateway

app = FastAPI(title='启思学习助手 · 实验一', version='1.0')
orchestrator = SimpleNamespace(llm=LLMGateway())
gateway_lock = Lock()

class ChatReq(BaseModel):
    learner_id: str = 'u_1001'
    message: str
    temperature: float = Field(default=0.7, ge=0, le=2)

class LearnReq(ChatReq):
    node_id: str

class TestReq(BaseModel):
    message: str = '用生活例子解释什么是收敛。'
    temperature: float = Field(default=0.7, ge=0, le=2)

def rule_reply(message):
    if '收敛' in message:
        return '当前为离线规则模式。收敛是指一个数列逐渐接近某个确定值。例如，每次走完距离墙壁剩余距离的一半，距离会趋近于零。'
    if '怎么用' in message or '学习' in message:
        return '当前为离线规则模式。你可以选择知识点学习、复习概念或制定学习计划。开放问题请在模型恢复后重试。'
    return '当前大模型暂不可用，已切换为规则引擎。你仍可使用基本学习功能，或稍后重试。'

def respond(message, temperature, context=None):
    msg = message.strip()
    if not msg:
        raise HTTPException(status_code=400, detail='消息不能为空')
    start = perf_counter()
    messages = [{'role':'system','content':'你是启思学习助手，回答简洁、准确。' + (context or '')},
                {'role':'user','content':msg}]
    with gateway_lock:
        gateway = orchestrator.llm
        reply = gateway.chat(messages, temperature=temperature, max_tokens=400)
        error = gateway.last_error
        first = gateway.first_text_seconds
        model = gateway.model
    source = 'llm' if reply else 'rule'
    if not reply:
        reply = rule_reply(msg)
        first = None  # Rule path is non-streaming; no separate first-token metric.
        model = 'rule-engine'
    return {'reply': reply, 'source': source, 'model': model,
            'first_text_seconds': round(first, 6) if first is not None else None,
            'elapsed_seconds': round(perf_counter()-start, 6),
            'reply_length': len(reply), 'last_error': error}

@app.get('/api/llm/status')
def status():
    return orchestrator.llm.status()

@app.post('/api/llm/test')
def llm_test(req: TestReq = TestReq()):
    result = respond(req.message, req.temperature)
    return {'ok': result['source'] == 'llm', **result}

@app.post('/api/chat')
def chat(req: ChatReq):
    return respond(req.message, req.temperature)

@app.post('/api/learn')
def learn(req: LearnReq):
    # Independently implemented minimal knowledge-point endpoint, not original course graph.
    return respond(req.message, req.temperature, ' 当前知识点：' + req.node_id)

@app.get('/', include_in_schema=False)
def home():
    return RedirectResponse('/app/')

build = Path(__file__).resolve().parent.parent / 'frontend-react' / 'dist'
if build.is_dir():
    app.mount('/app', StaticFiles(directory=build, html=True), name='frontend')
else:
    @app.get('/app/', response_class=HTMLResponse, include_in_schema=False)
    def missing_build():
        return '<h2>前端尚未构建</h2><p>请在 frontend-react 运行 npm install 和 npm run build，然后重启后端。</p><a href="/docs">接口文档</a>'
