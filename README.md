# 实验一：大模型网页
本工程依据实验指南独立搭建，并非教师的原始启思工程。保留指定的目录结构及接口。导师页是最小实现，没有原始课程知识图谱或检索模块。

## Windows 启动
1. 解压到英文路径，例如 `Documents/Lab01_Qisi`。
2. 在 PowerShell 执行 `python --version`、`node --version`。如无 Node.js，先安装支持 Vite 6 的 Node.js LTS。
3. 双击 `start_lab.bat`，它会创建独立 Python 环境、安装依赖、构建 React 并启动后端。保持窗口开启。
4. 浏览器访问 http://127.0.0.1:8000/app/ 和 http://127.0.0.1:8000/docs 。

## 无 Key 测试
默认不配置 Key 即使用规则引擎。在自由问答输入“用生活例子解释什么是收敛。”，检查来源为规则引擎。另开 PowerShell，进入 `prototype/backend`，运行：

```powershell
.\.venv\Scripts\python.exe measure.py --mode rule
```

## 真实模型测试
在 `prototype/backend/.env` 填写实际的 provider、兼容 API 根地址（含 /v1 或供应商要求的版本路径）、真实模型 ID、API Key。支持自定义兼容服务；具体值由供应商提供。不要发送或提交真实 Key。停止后端（Ctrl+C），再运行 `.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000`。
在 `/docs` 检查 `/api/llm/status` 和 `/api/llm/test`，再执行：

```powershell
.\.venv\Scripts\python.exe measure.py --mode llm
```

两种温度各测三次。结果保存在 `prototype/backend/results` 下的 JSON 与 CSV。只有 `source=llm` 才算真实模型成功。上游 SSE 首个非空文本片段到达时间作为首字耗时近似值；非流式上游与规则回复无独立首字时间，记为空，另记录完整响应耗时。网页接收完整回复，不是流式渲染。网页可连续发送问题，不传递历史上下文，不声称完成多轮上下文加分项。

## 降级测试
备份配置但不要上传，清空 `.env` 中 Key，重启后端；重新发问，确认 source=rule、界面显示规则引擎，接口非 500。恢复真实配置时再次重启。

## 报告所需证据
自由问答页（真实模型）；降级页；Swagger `/api/chat` 与空消息 400；模型状态；两组测量 CSV/JSON。质量评分需对照真实输出进行人工评价。提交时不要包含 `.env`、`.venv`、`node_modules`。
