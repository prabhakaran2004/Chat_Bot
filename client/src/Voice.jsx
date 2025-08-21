import React, { useRef } from 'react'

export default function Voice({ text }){
  const audioRef = useRef()
  function speak(){
    if(!('speechSynthesis' in window)) return
    const u = new SpeechSynthesisUtterance(text)
    window.speechSynthesis.speak(u)
  }
  return (
    <button onClick={speak} disabled={!text}>🔊 Speak</button>
  )
}
