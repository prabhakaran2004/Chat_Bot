import React, { useState } from 'react'
import Voice from './Voice.jsx'

const API_BASE = import.meta.env.VITE_API_BASE || '/api'

function Message({m}){
  return (
    <div style={{marginBottom:16}}>
      <div style={{fontWeight:'bold'}}>{m.role === 'user' ? 'You' : 'Bot'}</div>
      <div>{m.text}</div>
      {m.role==='assistant' && <Voice text={m.text} />}
      {m.sources?.length ? (
        <ul>
          {m.sources.map((s,i)=> (
            <li key={i}><a href={s.url} target="_blank" rel="noreferrer">[{i+1}] {s.title || s.url}</a></li>
          ))}
        </ul>
      ) : null}
      {m.alerts?.length ? (
        <div style={{background:'#fff3cd', padding:8, borderRadius:4}}>
          <strong>Safety alerts:</strong>
          <ul>
            {m.alerts.map((a,i)=> (
              <li key={i}>{a.product} — {a.reason} ({a.recall_initiation_date})</li>
            ))}
          </ul>
        </div>
      ) : null}
    </div>
  )
}

export default function App(){
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [mode, setMode] = useState('patient')
  const [language, setLanguage] = useState('en')
  const [loading, setLoading] = useState(false)

  async function send(){
    if(!input.trim()) return
    const q = input
    setMessages(m => [...m, {role:'user', text:q}])
    setInput('')
    setLoading(true)
    try{
      const r = await fetch(`${API_BASE}/ask`, {
        method:'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({query:q, mode, language})
      })
      const data = await r.json()
      setMessages(m => [...m, {role:'assistant', text:data.answer, sources:data.sources, alerts:data.alerts}])
    }catch(e){
      setMessages(m => [...m, {role:'assistant', text:`Error: ${e}`}])
    }finally{
      setLoading(false)
    }
  }

  async function exportPdf(){
    const lastUser = [...messages].reverse().find(m=>m.role==='user')
    if(!lastUser) return
    const r = await fetch(`${API_BASE}/export/pdf`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({query:lastUser.text, mode, language})
    })
    const blob = await r.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'drug_info.pdf'
    a.click()
    window.URL.revokeObjectURL(url)
  }

  return (
    <div style={{maxWidth:800, margin:'0 auto', padding:16, fontFamily:'system-ui, sans-serif'}}>
      <h2>Drug Info Chatbot</h2>
      <div style={{display:'flex', gap:8, marginBottom:8}}>
        <select value={mode} onChange={e=>setMode(e.target.value)}>
          <option value="patient">Patient Mode</option>
          <option value="doctor">Doctor Mode</option>
        </select>
        <select value={language} onChange={e=>setLanguage(e.target.value)}>
          <option value="en">English</option>
          <option value="es">Spanish</option>
          <option value="fr">French</option>
          <option value="hi">Hindi</option>
          <option value="zh">Chinese</option>
        </select>
        <button onClick={exportPdf} disabled={!messages.length}>Export PDF</button>
      </div>
      <div style={{border:'1px solid #ddd', borderRadius:8, padding:16, minHeight:300}}>
        {messages.map((m,i)=> <Message key={i} m={m} />)}
        {loading && <div>Loading...</div>}
      </div>
      <div style={{display:'flex', gap:8, marginTop:8}}>
        <input style={{flex:1}} value={input} onChange={e=>setInput(e.target.value)} placeholder="Ask about a drug..." onKeyDown={e=> e.key==='Enter' && send()} />
        <button onClick={send}>Send</button>
      </div>
    </div>
  )
}
