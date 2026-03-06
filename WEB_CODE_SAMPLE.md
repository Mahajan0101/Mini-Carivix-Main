# MINI CARIVIX - WEB APPLICATION CODE SAMPLES

## Table of Contents
1. [Frontend Setup](#frontend-setup)
2. [Main Application](#main-application)
3. [Home Page with Chat](#home-page)
4. [AI Visualization Component](#ai-visualization)
5. [Authentication](#authentication)
6. [Services Layer](#services)
7. [Styling](#styling)

---

## 1. FRONTEND SETUP

### package.json
```json
{
  "name": "mini-carivix",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "@supabase/supabase-js": "^2.94.0",
    "axios": "^1.13.4",
    "canvas-confetti": "^1.9.4",
    "html-to-image": "^1.11.13",
    "lucide-react": "^0.344.0",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "recharts": "^3.7.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.1",
    "autoprefixer": "^10.4.18",
    "tailwindcss": "^3.4.1",
    "typescript": "^5.5.3",
    "vite": "^7.3.1"
  }
}
```

### vite.config.ts
```typescript
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  optimizeDeps: {
    exclude: ['lucide-react'],
  },
});
```


### tailwind.config.js
```javascript
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        gravix: ['Gravix', 'Orbitron', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
```

### index.html
```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <link rel="icon" type="image/png" href="/logo.png" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CARIVIX - Ask. Visualize. Achieve</title>
</head>
<body>
  <div id="root"></div>
  <script type="module" src="/src/main.tsx"></script>
</body>
</html>
```

---

## 2. MAIN APPLICATION

### src/main.tsx
```typescript
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.tsx';
import './index.css';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>
);
```


### src/App.tsx
```typescript
import { useState, useEffect } from 'react';
import Navigation from './components/Navigation';
import Home from './pages/Home';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Profile from './pages/Profile';
import { authService, User } from './services/authService';

function App() {
  const [currentPage, setCurrentPage] = useState('home');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [showLandingOnHome, setShowLandingOnHome] = useState(false);

  useEffect(() => {
    const checkUser = async () => {
      const user = await authService.getCurrentUser();
      if (user) {
        setIsLoggedIn(true);
        setCurrentUser(user);
      }
    };
    checkUser();
  }, []);

  const handleLogin = (user?: User) => {
    setIsLoggedIn(true);
    if (user) setCurrentUser(user);
    setCurrentPage('home');
    setShowLandingOnHome(false);
  };

  const handleLogout = () => {
    authService.logout();
    setIsLoggedIn(false);
    setCurrentUser(null);
    setCurrentPage('home');
    setShowLandingOnHome(true);
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'home':
        return <Home isLoggedIn={isLoggedIn} forceLanding={showLandingOnHome} />;
      case 'login':
        return <Login onLogin={handleLogin} onNavigate={setCurrentPage} />;
      case 'signup':
        return <Signup onNavigate={setCurrentPage} onLogin={handleLogin} />;
      case 'profile':
        return isLoggedIn ? <Profile onNavigate={setCurrentPage} /> : <Home isLoggedIn={false} />;
      default:
        return <Home isLoggedIn={isLoggedIn} />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navigation
        currentPage={currentPage}
        onNavigate={setCurrentPage}
        isLoggedIn={isLoggedIn}
        currentUser={currentUser}
        onLogout={handleLogout}
      />
      {renderPage()}
    </div>
  );
}

export default App;
```


---

## 3. HOME PAGE WITH CHAT

### src/pages/Home.tsx (Simplified Core)
```typescript
import { Send, Plus, Mic, Paperclip, Sparkles } from 'lucide-react';
import { useState, useRef, useEffect } from 'react';
import { chatService, Message, Chat } from '../services/chatService';
import { aiService } from '../services/aiService';
import AIVisualization from '../components/AIVisualization';

interface HomeProps {
  isLoggedIn: boolean;
  forceLanding?: boolean;
}

export default function Home({ isLoggedIn, forceLanding }: HomeProps) {
  const [inputMessage, setInputMessage] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [previousChats, setPreviousChats] = useState<Chat[]>([]);
  const [selectedChatId, setSelectedChatId] = useState<string | null>(null);
  const chatContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (isLoggedIn) loadChats();
  }, [isLoggedIn]);

  useEffect(() => {
    if (selectedChatId) loadMessages(selectedChatId);
  }, [selectedChatId]);

  const loadChats = async () => {
    const chats = await chatService.getChats();
    setPreviousChats(chats);
    if (chats.length > 0 && !selectedChatId) {
      setSelectedChatId(chats[0].id);
    }
  };

  const loadMessages = async (chatId: string) => {
    const msgs = await chatService.getMessages(chatId);
    setMessages(msgs);
  };

  const handleNewChat = async () => {
    const newChat = await chatService.createChat('New Conversation');
    if (newChat) {
      setPreviousChats([newChat, ...previousChats]);
      setSelectedChatId(newChat.id);
    }
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || !isLoggedIn) return;

    let currentChatId = selectedChatId;
    if (!currentChatId) {
      const newChat = await chatService.createChat("New Conversation");
      if (newChat) {
        currentChatId = newChat.id;
        setSelectedChatId(newChat.id);
        setPreviousChats([newChat, ...previousChats]);
      } else return;
    }

    // Save user message
    const userMessage: Partial<Message> = {
      text: inputMessage,
      is_user: true,
    };
    const savedUserMsg = await chatService.sendMessage(currentChatId, userMessage);
    if (savedUserMsg) setMessages((prev) => [...prev, savedUserMsg]);

    const query = inputMessage;
    setInputMessage('');

    try {
      // Call AI Backend
      const aiResponse = await aiService.analyzeQuery(query);

      // Auto-name chat based on AI response
      if (messages.length === 0) {
        const intelligentTitle = aiResponse.entities.length > 0
          ? `${aiResponse.intent}: ${aiResponse.entities.join(', ')}`
          : `${aiResponse.intent} Analysis`;
        await chatService.updateChat(currentChatId, intelligentTitle);
        setPreviousChats(prev => prev.map(c =>
          c.id === currentChatId ? { ...c, title: intelligentTitle } : c
        ));
      }

      // Prepare bot message with chart data
      let botMessage: Partial<Message> = {
        is_user: false,
        text: aiResponse.ai_analysis,
        analysis: aiResponse.ai_analysis,
        chartType: aiResponse.chart_type
      };

      // Transform data for visualization
      const rawData = aiResponse.response;
      const sourceData = rawData.summary || rawData;

      if (sourceData && Array.isArray(sourceData)) {
        botMessage.chartData = sourceData.map((item: any) => ({
          name: item.name || 'Data',
          value: item.value || 0,
          sales: item.Sales_units || 0,
          profits: item.Profit || 0
        }));
      }

      const savedBotMsg = await chatService.sendMessage(currentChatId, botMessage);
      if (savedBotMsg) setMessages((prev) => [...prev, savedBotMsg]);

    } catch (error) {
      console.error('Error:', error);
    }
  };

  if (!isLoggedIn || forceLanding) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-teal-50 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-6xl font-black mb-4">ASK. VISUALIZE. ACHIEVE.</h1>
          <p className="text-xl text-gray-600 mb-8">AI-powered data insights</p>
          <button className="px-8 py-4 bg-gradient-to-r from-blue-600 to-teal-600 text-white rounded-2xl font-bold">
            Get Started
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex">
      {/* Sidebar */}
      <div className="w-72 bg-white border-r p-4">
        <button onClick={handleNewChat} className="w-full flex items-center justify-center space-x-2 px-4 py-3 bg-blue-600 text-white rounded-xl mb-4">
          <Plus className="w-5 h-5" />
          <span>New Chat</span>
        </button>
        <div className="space-y-2">
          {previousChats.map((chat) => (
            <button
              key={chat.id}
              onClick={() => setSelectedChatId(chat.id)}
              className={`w-full text-left p-3 rounded-xl ${selectedChatId === chat.id ? 'bg-blue-50' : 'hover:bg-gray-50'}`}
            >
              {chat.title}
            </button>
          ))}
        </div>
      </div>

      {/* Main Chat */}
      <div className="flex-1 flex flex-col">
        <div ref={chatContainerRef} className="flex-1 overflow-y-auto p-8">
          {messages.map((message) => (
            <div key={message.id} className={`mb-4 ${message.is_user ? 'text-right' : 'text-left'}`}>
              <div className={`inline-block px-6 py-4 rounded-3xl ${message.is_user ? 'bg-blue-600 text-white' : 'bg-gray-100'}`}>
                <p>{message.text}</p>
                {message.chartData && (
                  <AIVisualization
                    data={message.chartData}
                    type={message.chartType || 'bar'}
                    title={message.text}
                    explanation={message.analysis || ''}
                  />
                )}
              </div>
            </div>
          ))}
        </div>

        {/* Input */}
        <div className="p-6 border-t">
          <div className="flex items-center space-x-3 bg-gray-100 rounded-2xl p-3">
            <button className="p-2"><Paperclip className="w-5 h-5" /></button>
            <input
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
              placeholder="Ask anything..."
              className="flex-1 bg-transparent outline-none"
            />
            <button className="p-2"><Mic className="w-5 h-5" /></button>
            <button onClick={handleSendMessage} className="p-3 bg-blue-600 text-white rounded-xl">
              <Send className="w-5 h-5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
```


---

## 4. AI VISUALIZATION COMPONENT

### src/components/AIVisualization.tsx
```typescript
import React from 'react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell
} from 'recharts';
import { Download, Volume2 } from 'lucide-react';

interface AIVisualizationProps {
  data: any[];
  type: string;
  title: string;
  explanation: string;
}

const COLORS = ['#6366f1', '#ec4899', '#f59e0b', '#10b981', '#3b82f6'];

const AIVisualization: React.FC<AIVisualizationProps> = ({ data, type, title, explanation }) => {
  const renderChart = () => {
    switch (type.toLowerCase()) {
      case 'pie':
        return (
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={120} label>
              {data.map((_, index) => <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />)}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        );
      
      case 'line':
        return (
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="value" stroke="#6366f1" strokeWidth={3} />
            <Line type="monotone" dataKey="sales" stroke="#ec4899" strokeWidth={3} />
          </LineChart>
        );
      
      case 'bar':
      default:
        return (
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="value" fill="#6366f1" radius={[6, 6, 0, 0]} />
            <Bar dataKey="sales" fill="#ec4899" radius={[6, 6, 0, 0]} />
          </BarChart>
        );
    }
  };

  return (
    <div className="w-full max-w-4xl mx-auto my-6 bg-slate-900 rounded-2xl p-6 shadow-2xl">
      <div className="flex justify-between items-center mb-6">
        <h3 className="text-lg font-bold text-white">{title}</h3>
        <div className="flex gap-2">
          <button className="p-2 bg-slate-800 text-white rounded-xl hover:bg-slate-700">
            <Volume2 className="w-5 h-5" />
          </button>
          <button className="p-2 bg-indigo-600 text-white rounded-xl hover:bg-indigo-500">
            <Download className="w-5 h-5" />
          </button>
        </div>
      </div>

      <div className="h-[350px] w-full mb-6">
        <ResponsiveContainer width="100%" height="100%">
          {renderChart()}
        </ResponsiveContainer>
      </div>

      <div className="bg-slate-800 rounded-xl p-4">
        <p className="text-slate-300 text-sm leading-relaxed italic">"{explanation}"</p>
      </div>
    </div>
  );
};

export default AIVisualization;
```


---

## 5. AUTHENTICATION

### src/pages/Login.tsx
```typescript
import { useState } from 'react';
import { Mail, Lock, MapPin, ArrowRight, Loader2 } from 'lucide-react';
import { authService, User } from '../services/authService';

interface LoginProps {
  onLogin: (user: User) => void;
  onNavigate: (page: string) => void;
}

export default function Login({ onLogin, onNavigate }: LoginProps) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [location, setLocation] = useState<{ lat: number; lng: number } | null>(null);

  const handleGetLocation = () => {
    if (!navigator.geolocation) {
      alert('Geolocation is not supported');
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLocation({
          lat: position.coords.latitude,
          lng: position.coords.longitude
        });
      },
      (error) => {
        console.error('Location error:', error);
        alert('Unable to get location');
      }
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!location) {
      setError('Location is required for security');
      return;
    }

    setIsLoading(true);
    setError('');

    try {
      const user = await authService.login(email, password, location);
      onLogin(user);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-teal-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md p-8">
        <h2 className="text-3xl font-bold text-center mb-6 bg-gradient-to-r from-blue-600 to-teal-600 bg-clip-text text-transparent">
          Welcome Back
        </h2>

        {error && (
          <div className="bg-red-50 text-red-600 p-3 rounded-lg text-sm mb-4">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="text-sm font-medium text-gray-700">Email</label>
            <div className="relative mt-1">
              <Mail className="w-5 h-5 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full pl-10 pr-4 py-3 border rounded-xl focus:ring-2 focus:ring-blue-500"
                placeholder="you@company.com"
              />
            </div>
          </div>

          <div>
            <label className="text-sm font-medium text-gray-700">Password</label>
            <div className="relative mt-1">
              <Lock className="w-5 h-5 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full pl-10 pr-4 py-3 border rounded-xl focus:ring-2 focus:ring-blue-500"
                placeholder="••••••••"
              />
            </div>
          </div>

          <div>
            <button
              type="button"
              onClick={handleGetLocation}
              className={`w-full flex items-center justify-center space-x-2 py-3 rounded-xl border ${
                location ? 'bg-green-50 border-green-500 text-green-600' : 'bg-gray-50 border-gray-300'
              }`}
            >
              <MapPin className="w-5 h-5" />
              <span>{location ? 'Location Detected ✓' : 'Share Location'}</span>
            </button>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full flex items-center justify-center space-x-2 bg-gradient-to-r from-blue-600 to-teal-600 text-white py-3 rounded-xl hover:shadow-lg disabled:opacity-70"
          >
            {isLoading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <>
                <span>Sign In</span>
                <ArrowRight className="w-5 h-5" />
              </>
            )}
          </button>
        </form>

        <div className="mt-6 text-center">
          <button
            onClick={() => onNavigate('signup')}
            className="text-blue-600 hover:underline"
          >
            Don't have an account? Sign up
          </button>
        </div>
      </div>
    </div>
  );
}
```


---

## 6. SERVICES LAYER

### src/lib/supabase.ts
```typescript
import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

export const supabase = createClient(
  supabaseUrl || 'https://placeholder.supabase.co',
  supabaseAnonKey || 'placeholder'
);
```

### src/services/authService.ts
```typescript
import { supabase } from '../lib/supabase';

export interface User {
  id: string;
  name: string;
  email: string;
  joinedDate: string;
  company?: string;
  title?: string;
  location?: { lat: number; lng: number };
}

export const authService = {
  signup: async (name: string, email: string, password: string, location?: { lat: number; lng: number }): Promise<User> => {
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: {
        data: { name, company: 'Acme Corporation', title: 'Data Analyst', location },
      },
    });

    if (error) throw new Error(error.message);
    if (!data.user) throw new Error('Signup failed');

    return {
      id: data.user.id,
      name: data.user.user_metadata.name || name,
      email: data.user.email || email,
      joinedDate: data.user.created_at,
      company: data.user.user_metadata.company,
      title: data.user.user_metadata.title,
      location: data.user.user_metadata.location
    };
  },

  login: async (email: string, password: string, location?: { lat: number; lng: number }): Promise<User> => {
    const { data, error } = await supabase.auth.signInWithPassword({ email, password });

    if (error) throw new Error(error.message);
    if (!data.user) throw new Error('Login failed');

    if (location) {
      await supabase.auth.updateUser({ data: { location } });
    }

    return {
      id: data.user.id,
      name: data.user.user_metadata.name || 'User',
      email: data.user.email || email,
      joinedDate: data.user.created_at,
      company: data.user.user_metadata.company,
      title: data.user.user_metadata.title,
      location: location || data.user.user_metadata.location
    };
  },

  logout: async (): Promise<void> => {
    const { error } = await supabase.auth.signOut();
    if (error) throw new Error(error.message);
  },

  getCurrentUser: async (): Promise<User | null> => {
    const { data: { session } } = await supabase.auth.getSession();
    if (!session?.user) return null;

    const user = session.user;
    return {
      id: user.id,
      name: user.user_metadata.name || 'User',
      email: user.email || '',
      joinedDate: user.created_at,
      company: user.user_metadata.company,
      title: user.user_metadata.title,
      location: user.user_metadata.location,
    };
  }
};
```

### src/services/aiService.ts
```typescript
export interface AIResponse {
  intent: string;
  entities: string[];
  response: any;
  ai_analysis: string;
  chart_type: 'line' | 'bar' | 'pie' | 'area';
}

class AIService {
  async analyzeQuery(query: string): Promise<AIResponse> {
    try {
      const response = await fetch('http://localhost:8000/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query })
      });
      
      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
      return await response.json();
    } catch (error) {
      console.error('Error calling backend:', error);
      return {
        intent: 'ERROR',
        entities: [],
        response: { message: "Could not connect to API." },
        ai_analysis: "Connection failed.",
        chart_type: 'bar'
      };
    }
  }
}

export const aiService = new AIService();
```

### src/services/chatService.ts
```typescript
import { supabase } from '../lib/supabase';

export interface Message {
  id: string;
  chat_id: string;
  text: string;
  is_user: boolean;
  timestamp: Date;
  chartData?: any[];
  chartType?: string;
  analysis?: string;
}

export interface Chat {
  id: string;
  user_id: string;
  title: string;
  created_at: string;
}

export const chatService = {
  async getChats(): Promise<Chat[]> {
    const { data: { session } } = await supabase.auth.getSession();
    if (!session?.user) return [];

    const { data, error } = await supabase
      .from('chats')
      .select('*')
      .eq('user_id', session.user.id)
      .order('created_at', { ascending: false });

    if (error) {
      console.error('Error fetching chats:', error);
      return [];
    }
    return data || [];
  },

  async createChat(title: string): Promise<Chat | null> {
    const { data: { session } } = await supabase.auth.getSession();
    if (!session?.user) return null;

    const { data, error } = await supabase
      .from('chats')
      .insert([{ user_id: session.user.id, title }])
      .select()
      .single();

    if (error) {
      console.error('Error creating chat:', error);
      return null;
    }
    return data;
  },

  async updateChat(chatId: string, title: string): Promise<boolean> {
    const { error } = await supabase
      .from('chats')
      .update({ title })
      .eq('id', chatId);

    return !error;
  },

  async getMessages(chatId: string): Promise<Message[]> {
    const { data, error } = await supabase
      .from('messages')
      .select('*')
      .eq('chat_id', chatId)
      .order('timestamp', { ascending: true });

    if (error) {
      console.error('Error fetching messages:', error);
      return [];
    }

    return (data || []).map(m => ({
      ...m,
      timestamp: new Date(m.timestamp),
      chartData: m.chart_data,
      chartType: m.chart_type
    }));
  },

  async sendMessage(chatId: string, message: Partial<Message>): Promise<Message | null> {
    const { data, error } = await supabase
      .from('messages')
      .insert([{
        chat_id: chatId,
        text: message.text,
        is_user: message.is_user,
        chart_data: message.chartData,
        chart_type: message.chartType,
        analysis: message.analysis,
        timestamp: new Date().toISOString()
      }])
      .select()
      .single();

    if (error) {
      console.error('Error sending message:', error);
      return null;
    }

    return {
      ...data,
      timestamp: new Date(data.timestamp),
      chartData: data.chart_data,
      chartType: data.chart_type
    };
  },

  async deleteChat(chatId: string): Promise<boolean> {
    // Delete messages first
    await supabase.from('messages').delete().eq('chat_id', chatId);
    
    // Delete chat
    const { error } = await supabase.from('chats').delete().eq('id', chatId);
    return !error;
  }
};
```


---

## 7. STYLING

### src/index.css
```css
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400..900&display=swap');

@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --bg-primary: #f9fafb;
    --bg-secondary: #ffffff;
    --text-primary: #111827;
    --text-secondary: #4b5563;
    --border-color: rgba(0, 0, 0, 0.05);
    --nav-bg: rgba(255, 255, 255, 0.8);
  }

  .dark {
    --bg-primary: #0a1a1a;
    --bg-secondary: #1a2e2e;
    --text-primary: #f3f4f6;
    --text-secondary: #9ca3af;
    --border-color: rgba(255, 255, 255, 0.05);
    --nav-bg: rgba(10, 26, 26, 0.8);
  }

  body {
    @apply transition-colors duration-300;
    background-color: var(--bg-primary);
    color: var(--text-primary);
  }
}

@layer utilities {
  .bg-grid-pattern {
    background-image: linear-gradient(rgba(0,0,0,0.05) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,0,0,0.05) 1px, transparent 1px);
    background-size: 30px 30px;
  }

  .bg-gradient-mesh {
    background-color: var(--bg-primary);
    background-image:
      radial-gradient(at 0% 0%, rgba(20, 184, 166, 0.15) 0, transparent 50%),
      radial-gradient(at 50% 0%, rgba(14, 165, 233, 0.15) 0, transparent 50%),
      radial-gradient(at 100% 0%, rgba(168, 85, 247, 0.15) 0, transparent 50%);
  }

  .scrollbar-chat::-webkit-scrollbar {
    width: 10px;
  }

  .scrollbar-chat::-webkit-scrollbar-track {
    background: rgba(15, 23, 42, 0.03);
    border-radius: 10px;
  }

  .scrollbar-chat::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #14b8a6 0%, #0ea5e9 100%);
    border-radius: 10px;
    box-shadow: 0 0 15px rgba(20, 184, 166, 0.3);
  }
}
```

---

## 8. ENVIRONMENT SETUP

### .env.example
```env
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key-here
```

---

## 9. BACKEND API (Python FastAPI)

### virtual_assistant/api.py
```python
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pipeline import predict_intent, extract_entities, apply_filters, dataset

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/analyze")
async def analyze(request: Request):
    body = await request.json()
    user_text = body.get("query", "")
    
    # Predict intent
    intent, confidence = predict_intent(user_text)
    
    # Extract entities
    entities = extract_entities(user_text)
    
    # Filter data
    filtered_data = apply_filters(dataset.copy(), entities)
    
    # Determine chart type
    chart_type = "bar"
    if "trend" in user_text.lower():
        chart_type = "line"
    elif "distribution" in user_text.lower():
        chart_type = "pie"
    
    # Prepare response
    summary = filtered_data.groupby("region")["sales_amount"].sum().to_dict()
    
    return {
        "intent": intent,
        "entities": list(entities.keys()),
        "response": {"summary": [{"name": k, "value": v} for k, v in summary.items()]},
        "ai_analysis": f"Analysis shows {intent} with {len(summary)} regions",
        "chart_type": chart_type
    }
```

---

## 10. RUNNING THE APPLICATION

### Start Frontend
```bash
npm install
npm run dev
```

### Start Backend
```bash
cd virtual_assistant
pip install -r requirements.txt
python -m spacy download en_core_web_sm
uvicorn api:app --reload --port 8000
```

### Access
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## KEY FEATURES IMPLEMENTED

1. **Authentication**: Supabase-based auth with location tracking
2. **Chat Interface**: Real-time messaging with AI responses
3. **AI Visualization**: 20+ chart types (Bar, Line, Pie, Radar, etc.)
4. **Voice Input**: Web Speech API integration
5. **File Upload**: CSV/Excel support
6. **Chat History**: Persistent storage with Supabase
7. **Dark/Light Theme**: System-aware theme switching
8. **Responsive Design**: Mobile-first approach

---

## TECH STACK

**Frontend:**
- React 18.3.1
- TypeScript 5.5.3
- Vite 7.3.1
- Tailwind CSS 3.4.1
- Recharts 3.7.0
- Supabase JS 2.94.0

**Backend:**
- Python 3.9+
- FastAPI
- Pandas
- Scikit-learn
- spaCy
- Groq API (GPT-4)

---

This sample code provides the complete foundation for the Mini Carivix web application!
