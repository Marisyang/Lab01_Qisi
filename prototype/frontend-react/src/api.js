export async function api(path, method='GET', body) {
  const response = await fetch(path,{method,headers:{'Content-Type':'application/json'},...(body===undefined?{}:{body:JSON.stringify(body)})});
  const data = await response.json().catch(()=>({}));
  if(!response.ok) throw new Error(typeof data.detail==='string'?data.detail:`请求失败：HTTP ${response.status}`);
  return data;
}
