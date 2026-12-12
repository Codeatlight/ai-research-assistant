import React, { useState } from 'react';
import { Send, User, Cpu, Loader2 } from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../config';


const ChatInterface: React.FC<{ paperId: string }> = ({ paperId }) => {
  const [messages, setMessages] = useState([
    { role: 'ai', text: "Hello! I've read this paper. What would you like to know? For example, you could ask: 'What are the main limitations identified in the methodology?'" }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    
    const userMsg = input;
    setMessages(prev => [...prev, { role: 'user', text: userMsg }]);
    setInput('');
    setIsLoading(true);
    
    try {
        const response = await axios.post(`${API_BASE_URL}/api/chat/ask`, {
        paper_id: paperId,
        message: userMsg
      });
      setMessages(prev => [...prev, { role: 'ai', text: response.data.response }]);
    } catch (error) {
      console.error("Chat error:", error);
      const detail = axios.isAxiosError(error) ? error.response?.data?.detail : undefined;
      setMessages(prev => [...prev, { role: 'ai', text: typeof detail === 'string' ? detail : "Sorry, I encountered an error answering your question." }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full bg-theme-card neo-border neo-shadow-sm rounded-3xl overflow-hidden">
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg, i) => (
          <div key={i} className={`flex gap-4 max-w-[85%] ${msg.role === 'user' ? 'ml-auto flex-row-reverse' : ''}`}>
            <div className={`w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 neo-border ${msg.role === 'user' ? 'bg-neo-blue' : 'bg-neo-yellow'}`}>
              {msg.role === 'user' ? <User size={20} /> : <Cpu size={20} />}
            </div>
            <div className={`px-5 py-3 rounded-2xl neo-border neo-shadow-sm ${msg.role === 'user' ? 'bg-theme-card rounded-tr-none' : 'bg-theme-card rounded-tl-none whitespace-pre-wrap'}`}>
              <p className="leading-relaxed font-medium">{msg.text}</p>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex gap-4 max-w-[85%]">
            <div className="w-10 h-10 rounded-full flex items-center justify-center flex-shrink-0 neo-border bg-neo-yellow">
              <Cpu size={20} />
            </div>
            <div className="px-5 py-3 rounded-2xl bg-theme-card neo-border neo-shadow-sm rounded-tl-none flex items-center">
              <Loader2 className="w-6 h-6 animate-spin text-theme-text" />
            </div>
          </div>
        )}
      </div>
      <div className="p-6 bg-theme-muted border-t-2 border-black">
        <form onSubmit={handleSend} className="relative">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isLoading}
            placeholder="Ask a question about the uploaded paper..."
            className="w-full bg-theme-card neo-border neo-shadow-sm rounded-full pl-6 pr-14 py-4 focus:outline-none focus:ring-4 focus:ring-neo-yellow text-theme-text font-bold disabled:opacity-50 transition-all"
          />
          <button type="submit" disabled={isLoading} className="absolute right-3 top-1/2 -translate-y-1/2 p-2 bg-neo-orange text-theme-card rounded-full neo-border hover:-translate-y-2 hover:neo-shadow-sm transition-all disabled:opacity-50">
            <Send size={20} />
          </button>
        </form>
      </div>
    </div>
  );
};

export default ChatInterface;
