import React,{useState,useEffect,useRef} from 'react';
import {api} from '../api.js';
export default function FreeChat({onResult, mode='chat'}) {
  const [messages,setMessages]=useState([]),[draft,setDraft]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState(''),[last,setLast]=useState(''),[temp,setTemp]=useState(0.7);
  const end=useRef(null), running=useRef(false);
  useEffect(()=>{end.current?.scrollIntoView({behavior:'smooth',block:'end'});},[messages,busy,error]);
  async function send(text,retry=false){
    const message=text.trim();if(!message||running.current)return;
    running.current=true;setBusy(true);setError('');setLast(message);
    if(!retry){setMessages(m=>[...m,{role:'user',text:message}]);setDraft('');}
    try{
      const result=await api(mode==='learn'?'/api/learn':'/api/chat','POST',{learner_id:'u_1001',message,temperature:temp,...(mode==='learn'?{node_id:'收敛'}:{})});
      setMessages(m=>[...m,{role:'assistant',text:result.reply,...result}]);onResult?.(result);
    }catch(e){setError(e.message);}finally{setBusy(false);running.current=false;}
  }
  return <section className="chat"><div className="chat-head"><div><small>LEARNING STUDIO</small><h1>{mode==='learn'?'知识点导师':'自由问答'}</h1><p>{mode==='learn'?'当前知识点：收敛':'从一个问题开始，探索你的学习主题。'}</p></div><label>Temperature <select value={temp} onChange={e=>setTemp(Number(e.target.value))} disabled={busy}><option value={0.2}>0.2</option><option value={0.7}>0.7</option><option value={0.9}>0.9</option></select></label></div>
  <div className="messages">{!messages.length&&<div className="intro"><h2>今天想了解什么？</h2><p>试试课程指定的测试问题，或者提出自己的问题。</p><button onClick={()=>send('用生活例子解释什么是收敛。')}>用生活例子解释什么是收敛。 ↗</button></div>}
  {messages.map((m,i)=><article key={i} className={'message '+m.role}><div className="who">{m.role==='user'?'你':'启思助手'} {m.role==='assistant'&&<span className={'tag '+m.source}>{m.source==='llm'?m.model:'规则引擎'}</span>}</div><div className="bubble">{m.text}</div>{m.role==='assistant'&&<div className="metrics">响应 {m.elapsed_seconds?.toFixed(3)} s · {m.reply_length} 字 {m.first_text_seconds!=null&&` · 上游首段 ${m.first_text_seconds.toFixed(3)} s`}{m.last_error&&` · ${m.last_error}`}</div>}</article>)}
  {busy&&<p role="status" className="notice">思考中…</p>}{error&&<div className="error" role="alert">{error} <button onClick={()=>send(last,true)} disabled={busy}>重试</button></div>}<div ref={end}/></div>
  <form onSubmit={e=>{e.preventDefault();send(draft);}}><textarea aria-label="输入问题" placeholder="输入问题，按 Enter 发送" value={draft} onChange={e=>setDraft(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.nativeEvent.isComposing){e.preventDefault();send(draft);}}}/><button disabled={busy||!draft.trim()} type="submit">{busy?'思考中…':'发送 ↑'}</button></form><p className="footnote">规则引擎是离线兜底，不具备开放生成能力。当前独立问答不传递历史上下文。</p></section>;
}
