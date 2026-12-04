import React,{useEffect,useState} from 'react';
import {api} from './api.js';
import FreeChat from './components/FreeChat.jsx';
export default function App(){
 const [status,setStatus]=useState(null),[mode,setMode]=useState('chat'),[last,setLast]=useState(null);
 useEffect(()=>{api('/api/llm/status').then(setStatus).catch(()=>setStatus({enabled:false,last_error:'后端连接失败'}));},[]);
 return <main><aside><div className="brand">启思<span>QISI / LAB 01</span></div><div className="nav-label">学习空间</div><button className={mode==='chat'?'active':''} onClick={()=>setMode('chat')}>自由问答</button><button className={mode==='learn'?'active':''} onClick={()=>setMode('learn')}>知识点导师</button><a href="/docs" target="_blank" rel="noreferrer">接口文档 ↗</a><div className="aside-note">大模型网页<br/>通用对话与降级设计</div></aside><div className="workspace"><header><span>个人学习智能体 / 实验一</span><span className={'status '+((last?last.source==='llm':status?.enabled)?'online':'offline')}>{status===null?'检查模型中…':last?.source==='rule'||!status.enabled?'规则引擎 · 离线模式':last?.source==='llm'?last.model:'模型已配置 · 待验证'}</span></header><FreeChat key={mode} mode={mode} onResult={setLast}/></div></main>;
}
