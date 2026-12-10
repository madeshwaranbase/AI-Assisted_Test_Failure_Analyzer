import { useEffect, useState } from 'react'
import { Activity, AlertTriangle, CheckCircle2, Upload, RefreshCw, Bug, BrainCircuit, ShieldCheck } from 'lucide-react'

type Analysis = { id:number; filename:string; framework:string; test_name:string; status:string; category:string; root_cause:string; confidence:number; recommendation:string; provider:string; created_at:string }
const API = ''
export default function App() {
  const [items,setItems] = useState<Analysis[]>([])
  const [metrics,setMetrics] = useState<any>({total_analyses:0,failed_tests:0,categories:{}})
  const [selected,setSelected] = useState<Analysis|null>(null)
  const [busy,setBusy] = useState(false)
  const [message,setMessage] = useState('')
  async function refresh() {
    try {
      const [a,m] = await Promise.all([fetch(`${API}/api/v1/analyses`),fetch(`${API}/api/v1/metrics`)])
      if (!a.ok || !m.ok) throw new Error('API unavailable')
      const rows = await a.json(); setItems(rows); setMetrics(await m.json())
      if (selected) setSelected(rows.find((x:Analysis)=>x.id===selected.id) || null)
    } catch { setMessage('Cannot reach API. Start the backend with Docker Compose.') }
  }
  useEffect(()=>{ refresh(); const t=setInterval(refresh,10000); return ()=>clearInterval(t) },[])
  async function upload(e:React.ChangeEvent<HTMLInputElement>) {
    const file=e.target.files?.[0]; if(!file) return
    setBusy(true); setMessage('')
    try {
      const form=new FormData(); form.append('file',file)
      const res=await fetch('/api/v1/evidence',{method:'POST',body:form})
      const data=await res.json()
      if(!res.ok) throw new Error(data.detail || 'Upload failed')
      setSelected(data); setMessage('Evidence analyzed successfully.'); await refresh()
    } catch(err:any) { setMessage(err.message) } finally { setBusy(false); e.target.value='' }
  }
  async function draft(id:number) {
    const res=await fetch(`/api/v1/analyses/${id}/jira-draft`,{method:'POST'})
    const data=await res.json()
    if(res.ok) { await navigator.clipboard.writeText(`Summary: ${data.summary}\\n\\n${data.description}`); setMessage('Jira draft copied to clipboard. It has not been submitted.') }
    else setMessage(data.detail || 'Could not create draft')
  }
  return <main className="shell">
    <header><div className="brand"><div className="logo"><BrainCircuit/></div><div><h1>Test Intelligence</h1><p>AI-assisted quality engineering platform</p></div></div><button className="ghost" onClick={refresh}><RefreshCw size={16}/> Refresh</button></header>
    <section className="hero"><div><span className="eyebrow">QUALITY ENGINEERING COMMAND CENTER</span><h2>Understand failures.<br/><em>Ship with confidence.</em></h2><p>Collect test evidence, identify likely root causes and turn noisy failures into actionable engineering insights.</p><label className="upload"><Upload size={18}/>{busy?'Analyzing…':'Upload test evidence'}<input type="file" accept=".xml,.json,.txt,.log,.md,.zip" onChange={upload} disabled={busy}/></label><small>JUnit XML · JSON · Logs · ZIP · Max size configured by server</small></div><div className="hero-art"><div className="orb"><Activity size={62}/></div><div className="float-card"><span className="pulse"/> Evidence-driven analysis</div></div></section>
    {message && <div className="notice">{message}</div>}
    <section className="stats">
      <div className="stat"><span>Total analyses</span><strong>{metrics.total_analyses}</strong><Activity/></div>
      <div className="stat"><span>Failed tests</span><strong>{metrics.failed_tests}</strong><AlertTriangle/></div>
      <div className="stat"><span>Failure rate</span><strong>{Math.round((metrics.failure_rate||0)*100)}%</strong><ShieldCheck/></div>
      <div className="stat"><span>Failure categories</span><strong>{Object.keys(metrics.categories||{}).length}</strong><BrainCircuit/></div>
    </section>
    <section className="content">
      <div className="panel"><div className="panel-head"><div><h3>Recent analyses</h3><p>Latest uploaded test evidence</p></div><span className="count">{items.length} records</span></div>
        {items.length===0?<div className="empty"><Upload size={28}/><b>No test evidence yet</b><span>Upload a JUnit report, JSON result or test log to begin.</span></div>:
        <div className="table-wrap"><table><thead><tr><th>Test / File</th><th>Framework</th><th>Classification</th><th>Confidence</th><th/></tr></thead><tbody>{items.map(x=><tr key={x.id} onClick={()=>setSelected(x)} className={selected?.id===x.id?'active':''}><td><b>{x.test_name}</b><small>{x.filename}</small></td><td>{x.framework}</td><td><span className={`tag ${x.category}`}>{x.category}</span></td><td>{Math.round(x.confidence*100)}%</td><td>›</td></tr>)}</tbody></table></div>}
      </div>
      <aside className="panel detail"><div className="panel-head"><div><h3>Failure insight</h3><p>Evidence-backed diagnosis</p></div><Bug/></div>
        {selected?<><div className="detail-title"><span className={`tag ${selected.category}`}>{selected.category}</span><h4>{selected.test_name}</h4><small>{selected.framework} · {selected.provider} analysis</small></div><div className="confidence"><div><span>Confidence score</span><b>{Math.round(selected.confidence*100)}%</b></div><div className="bar"><i style={{width:`${selected.confidence*100}%`}}/></div></div><h5>Likely root cause</h5><p>{selected.root_cause}</p><h5>Recommended action</h5><p>{selected.recommendation}</p><button className="secondary" onClick={()=>draft(selected.id)}><Bug size={16}/> Prepare Jira bug draft</button><small className="muted">Copies a draft. No external Jira issue is created.</small></>:<div className="empty compact"><CheckCircle2 size={28}/><b>Select an analysis</b><span>Choose a row to inspect its diagnosis.</span></div>}
      </aside>
    </section>
    <footer>AI Test Intelligence Platform <span>Human review required · AI output may be incorrect</span></footer>
  </main>
}
