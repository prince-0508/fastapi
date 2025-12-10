import { useEffect, useRef, useState } from 'react'
import { sendMessage, getConversation } from './api'
import type { ChatMessage } from './api'

export default function App() {
  const [input, setInput] = useState('')
  const [conversationId, setConversationId] = useState<string | undefined>(undefined)
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const listRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  const handleSend = async () => {
    const trimmed = input.trim()
    if (!trimmed) return

    const localConvId = conversationId
    const humanMsg: ChatMessage = {
      conversation_id: localConvId ?? 'pending',
      role: 'human',
      content: trimmed,
      created_at: new Date().toISOString(),
    }
    setMessages(prev => [...prev, humanMsg])
    setInput('')

    try {
      const res = await sendMessage(trimmed, localConvId)
      if (!conversationId) {
        setConversationId(res.conversation_id)
        const history = await getConversation(res.conversation_id)
        setMessages(history.messages)
      } else {
        // Append bot message
        const botMsg: ChatMessage = {
          conversation_id: conversationId,
          role: 'ai',
          content: res.response,
          created_at: new Date().toISOString(),
        }
        setMessages(prev => [...prev, botMsg])
      }
    } catch (e) {
      const err = e instanceof Error ? e.message : String(e)
      const botMsg: ChatMessage = {
        conversation_id: conversationId ?? 'pending',
        role: 'ai',
        content: `Error: ${err}`,
        created_at: new Date().toISOString(),
      }
      setMessages(prev => [...prev, botMsg])
    }
  }

  const handleKey = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') handleSend()
  }

  const startNew = () => {
    setConversationId(undefined)
    setMessages([])
  }

  return (
    <div style={{ maxWidth: 720, margin: '2rem auto', padding: '1rem', fontFamily: 'system-ui, sans-serif' }}>
      <h2>Chatbot</h2>
      <div style={{ display: 'flex', gap: 8, marginBottom: 8 }}>
        <button onClick={startNew}>New chat</button>
        <div style={{ opacity: 0.7 }}>Conversation: {conversationId ?? 'New'}</div>
      </div>
      <div ref={listRef} style={{ border: '1px solid #ddd', borderRadius: 8, padding: 12, height: 420, overflowY: 'auto' }}>
        {messages.map((m, i) => (
          <div key={i} style={{ marginBottom: 10, display: 'flex', justifyContent: m.role === 'human' ? 'flex-end' : 'flex-start' }}>
            <div style={{
              background: m.role === 'human' ? '#DCF8C6' : '#F1F0F0',
              padding: '8px 12px',
              borderRadius: 12,
              maxWidth: '80%'
            }}>
              <div style={{ fontSize: 12, color: '#666', marginBottom: 4 }}>{m.role.toUpperCase()}</div>
              <div>{m.content}</div>
            </div>
          </div>
        ))}
      </div>
      <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder="Type a message…"
          style={{ flex: 1, padding: 10, borderRadius: 8, border: '1px solid #ccc' }}
        />
        <button onClick={handleSend}>Send</button>
      </div>
    </div>
  )
}