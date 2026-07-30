'use client';

import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User } from 'lucide-react';
import Navbar from '@/components/Navbar';
import { chatWithAgent } from '@/lib/api';

interface Message {
  id:      number;
  role:    'user' | 'agent';
  content: string;
  agent?:  string;
}

const WELCOME_MESSAGE: Message = {
  id:      0,
  role:    'agent',
  content: 'Hello! I am BizPilot AI. Ask me anything about your business. Example: "How are my sales today?" or "What is my top selling product?"',
  agent:   'CEO Agent',
};

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([WELCOME_MESSAGE]);
  const [input,    setInput]    = useState('');
  const [loading,  setLoading]  = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef  = useRef<HTMLTextAreaElement>(null);
  const nextId    = useRef(1);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  async function sendMessage() {
    const text = input.trim();
    if (!text || loading) return;

    const userMsg: Message = { id: nextId.current++, role: 'user', content: text };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const response = await chatWithAgent(text, 'chat');
      const agentMsg: Message = {
        id:      nextId.current++,
        role:    'agent',
        content: response.reply,
        agent:   response.agent_used,
      };
      setMessages((prev) => [...prev, agentMsg]);
    } catch (err) {
      const errMsg: Message = {
        id:      nextId.current++,
        role:    'agent',
        content: 'Sorry, something went wrong. Please check if the backend server is running.',
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  }

  return (
    <>
      <Navbar />
      <div className="chat-container">
        {/* Messages */}
        <div className="chat-messages">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`message ${msg.role === 'user' ? 'message-user' : 'message-agent'}`}
            >
              <div className="message-avatar">
                {msg.role === 'user' ? <User size={14} /> : <Bot size={14} />}
              </div>
              <div className="message-bubble">{msg.content}</div>
            </div>
          ))}

          {/* Thinking indicator */}
          {loading && (
            <div className="message message-agent">
              <div className="message-avatar"><Bot size={14} /></div>
              <div className="message-bubble">
                <div className="thinking-dots">
                  <span /><span /><span />
                </div>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Input bar */}
        <div className="chat-input-bar">
          <textarea
            ref={inputRef}
            id="chat-input"
            className="chat-input"
            rows={1}
            placeholder="Ask a question... (Enter to send, Shift+Enter for new line)"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={loading}
          />
          <button
            id="btn-send"
            className="btn-send"
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            title="Send message"
          >
            <Send size={18} />
          </button>
        </div>
      </div>
    </>
  );
}
