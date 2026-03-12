import { useRef, useState, useEffect } from 'react';
import { Send, Plus, MessageSquare, TrendingUp, BarChart3, PieChart, Clock, Mic, Paperclip, FileText, Sparkles, ChevronRight, Edit2, Trash2, AlertTriangle } from 'lucide-react';
import { chatService, Message as DBMessage, Chat as DBChat } from '../services/chatService';
import { aiService } from '../services/aiService';
import LandingSections from '../components/LandingSections';
import AIVisualization from '../components/AIVisualization';
import WorkflowVisualizer from '../components/WorkflowVisualizer';

interface HomeProps {
  isLoggedIn: boolean;
  forceLanding?: boolean;
  onOpenChat?: () => void;
}

interface SpeechRecognitionEvent {
  results: {
    [index: number]: {
      [index: number]: {
        transcript: string;
      };
    };
  };
}

interface SpeechRecognitionErrorEvent {
  error: string;
}

type Message = DBMessage;
type Chat = DBChat;

export default function Home({ isLoggedIn, forceLanding, onOpenChat }: HomeProps) {
  const [inputMessage, setInputMessage] = useState('');
  const [isListening, setIsListening] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const chatContainerRef = useRef<HTMLDivElement>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [previousChats, setPreviousChats] = useState<Chat[]>([]);
  const [selectedChatId, setSelectedChatId] = useState<string | null>(null);
  const [editingChatId, setEditingChatId] = useState<string | null>(null);
  const [editingTitle, setEditingTitle] = useState('');
  const [deleteChatId, setDeleteChatId] = useState<string | null>(null);
  const [showDeleteModal, setShowDeleteModal] = useState(false);

  // Animation Re-trigger Logic
  const [animationKey, setAnimationKey] = useState(0);
  const [workflowRevealKey, setWorkflowRevealKey] = useState(0);
  const workflowRef = useRef<HTMLDivElement>(null);
  const lastScrollY = useRef(0);

  useEffect(() => {
    const handleScroll = () => {
      const currentScrollY = window.scrollY;
      if (currentScrollY === 0 && lastScrollY.current > 0) {
        setAnimationKey(prev => prev + 1);
      }
      lastScrollY.current = currentScrollY;
    };

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          setWorkflowRevealKey(prev => prev + 1);
        }
      });
    }, { threshold: 0.2 });

    if (workflowRef.current) observer.observe(workflowRef.current);

    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => {
      window.removeEventListener('scroll', handleScroll);
      observer.disconnect();
    };
  }, []);

  const renderAnimatedLetters = (text: string, startDelay: number, animKey: number, isGradient = false) => {
    return text.split('').map((char, i) => (
      <span
        key={`${animKey}-${i}`}
        className={`inline-block animate-reveal ${isGradient ? 'bg-gradient-to-r from-[#14b8a6] to-[#0ea5e9] bg-clip-text text-transparent' : ''}`}
        style={{ 
          animationDelay: `${startDelay + (i * 0.03)}s`,
          whiteSpace: char === ' ' ? 'pre' : 'normal'
        }}
      >
        {char}
      </span>
    ));
  };



  useEffect(() => {
    if (isLoggedIn) {
      loadChats();
    }
  }, [isLoggedIn]);

  useEffect(() => {
    if (selectedChatId) {
      loadMessages(selectedChatId);
    } else {
      setMessages([]);
    }
  }, [selectedChatId]);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (chatContainerRef.current && messages.length > 0) {
      chatContainerRef.current.scrollTo({
        top: chatContainerRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  }, [messages]);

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
    const newChat = await chatService.createChat('New Analysis');
    if (newChat) {
      setPreviousChats([newChat, ...previousChats]);
      setSelectedChatId(newChat.id);
    }
  };

  const handleRenameChat = async (chatId: string, newTitle: string) => {
    await chatService.updateChat(chatId, newTitle);
    setPreviousChats(chats => chats.map(c => c.id === chatId ? { ...c, title: newTitle } : c));
    setEditingChatId(null);
  };

  const handleDeleteChat = async () => {
    if (deleteChatId) {
      await chatService.deleteChat(deleteChatId);
      setPreviousChats(chats => chats.filter(c => c.id !== deleteChatId));
      if (selectedChatId === deleteChatId) {
        setSelectedChatId(previousChats.find(c => c.id !== deleteChatId)?.id || null);
      }
      setDeleteChatId(null);
      setShowDeleteModal(false);
    }
  };

  const handleUpdateChartTitle = async (messageId: string, newTitle: string) => {
    if (!selectedChatId) return;
    await chatService.updateMessage(messageId, { chartTitle: newTitle });
    setMessages(prev => prev.map(m => m.id === messageId ? { ...m, chartTitle: newTitle } : m));
  };

  const handleSendMessage = async () => {
    if (!inputMessage.trim() || !selectedChatId) return;

    const currentChatId = selectedChatId;
    const userMsgText = inputMessage.trim();
    setInputMessage('');

    // Save User Message
    const userMsg = await chatService.sendMessage(currentChatId, {
      is_user: true,
      text: userMsgText
    });
    if (userMsg) {
      setMessages((prev) => [...prev, userMsg]);
    }

    try {
      // Call Python Backend for Analysis
      const aiResponse = await aiService.analyzeQuery(userMsgText);

      // Intelligent Auto-naming logic based on Backend Analysis
      if (messages.length === 0) {
        let intelligentTitle = "New Analysis";

        const intentUpper = aiResponse.intent?.toUpperCase();

        if (intentUpper === "GREETING") {
          intelligentTitle = "Greeting";
        } else if (aiResponse.entities && Object.keys(aiResponse.entities).length > 0) {
          const entityValues = Object.values(aiResponse.entities).flat().filter(v => typeof v === 'string');
          const entityStr = entityValues.join(', ').replace('_', ' ').replace(/\b\w/g, c => c.toUpperCase());
          const truncatedEntities = entityStr.length > 15 ? entityStr.substring(0, 15) + '...' : entityStr;
          intelligentTitle = entityStr ? `${aiResponse.intent}: ${truncatedEntities}` : `${aiResponse.intent} Analysis`;
        } else {
          intelligentTitle = `${aiResponse.intent} Analysis`;
        }

        await chatService.updateChat(currentChatId, intelligentTitle);
        setPreviousChats(prev => prev.map(c =>
          c.id === currentChatId ? { ...c, title: intelligentTitle } : c
        ));
      }

      // Universal Data Transformation Engine for all 20+ Visualization Types
      let botMessage: Partial<Message> = {
        is_user: false,
        text: '',
        analysis: aiResponse.summary || `Intent: ${aiResponse.intent}`,
        chartType: aiResponse.visualization_type || undefined,
        image_base64: aiResponse.image_base64 || null // Capture the static visualization from backend
      };
      const rawData = aiResponse.json_output;

      const intentUpper = aiResponse.intent?.toUpperCase();

      if (intentUpper === 'PREDICT') {
        botMessage.text = "Here is the intelligent forecast based on your history.";
      } else if (intentUpper === 'TREND') {
        botMessage.text = "I've analyzed the historical trajectory of the requested metrics.";
      } else if (intentUpper === 'SUMMARISE' || intentUpper === 'COMPARE') {
        botMessage.text = "Analysis complete. Here is the categorized breakdown of your request.";
      } else if (intentUpper === 'GREETING') {
        botMessage.text = aiResponse.summary || rawData?.message || "Hello! How can I help you today?";
        botMessage.analysis = undefined;
      } else {
        botMessage.text = "Analysis processed successfully.";
      }

      // Universal Data Mapping
      // The backend now returns structured data in json_output
      const sourceData = rawData.data || rawData.summary || rawData.trend_analysis || rawData.monthly_comparisons || rawData;

      if (intentUpper !== 'GREETING') {
        if (sourceData && !sourceData.message) {
          if (Array.isArray(sourceData)) {
            botMessage.chartData = sourceData.map((item: any) => ({
              name: item.name || item.month || item.label || item.category || 'Data',
              value: item.value || item.Sales_units || item.count || 0,
              sales: item.Sales_units || item.sales || 0,
              profits: item.Profit || item.profits || 0,
              size: item.size || item.value || 100, // For treemap
              x: item.x || item.Sales_units || 0,   // For scatter
              y: item.y || item.Profit || 0         // For scatter
            }));
          } else if (typeof sourceData === 'object' && Object.keys(sourceData).length > 0) {
            botMessage.chartData = Object.keys(sourceData).map(key => {
              const val = sourceData[key];
              return {
                name: key.replace('_', ' ').replace('+', ' '),
                value: typeof val === 'object' ? (val.total || val.latest || val.sales || val.revenue || val.count || 0) : (val || 0),
                sales: val.Sales_units || val.sales || 0,
                profits: val.Profit || val.profits || 0,
                size: val.total || val || 100,
                x: val.rolling_average || val.sales || 0,
                y: val.latest_value || val.profits || 0
              };
            });
          }
        }
      }

      if (!botMessage.chartData && !botMessage.analysis) {
        botMessage.text = typeof rawData === 'string' ? rawData : (rawData.message || botMessage.text);
      }

      const savedBotMsg = await chatService.sendMessage(currentChatId, botMessage);
      if (savedBotMsg) {
        setMessages((prev) => [...prev, savedBotMsg]);
      }
    } catch (error) {
      console.error('Error in send message:', error);
      const errorMsg: Partial<Message> = {
        is_user: false,
        text: "I'm having trouble connecting to my analysis engine. Please ensure the backend server is running."
      };
      const savedErrorMsg = await chatService.sendMessage(currentChatId, errorMsg);
      if (savedErrorMsg) {
        setMessages((prev) => [...prev, savedErrorMsg]);
      }
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      // Logic for file processing would go here
      console.log('File selected:', file.name);
    }
  };



  const startVoiceRecognition = () => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.lang = 'en-US';

      recognition.onstart = () => {
        setIsListening(true);
      };

      recognition.onresult = (event: SpeechRecognitionEvent) => {
        const transcript = event.results[0][0].transcript;
        setInputMessage(transcript);
        setIsListening(false);
      };

      recognition.onerror = (event: SpeechRecognitionErrorEvent) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognition.start();
    } else {
      alert('Speech recognition is not supported in this browser.');
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  if (!isLoggedIn || (isLoggedIn && forceLanding)) {
    return (
      <div className="flex-1 relative overflow-visible transition-colors duration-300">

        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 md:py-32">
          <div className="text-center mb-16">
            <h1 key={animationKey} className="text-5xl md:text-8xl font-black text-[var(--text-primary)] mb-8 tracking-tighter">
              <div className="mb-2">
                {renderAnimatedLetters("ASK. ", 0.1, animationKey)}
                {renderAnimatedLetters("VISUALIZE.", 0.4, animationKey)}
              </div>
              <div className="block">
                {renderAnimatedLetters("ACHIEVE.", 0.8, animationKey, true)}
              </div>
            </h1>
            <p className="text-xl md:text-2xl text-gray-400 max-w-3xl mx-auto mb-12 font-light leading-relaxed tracking-wide">
              Transform natural language questions into powerful data insights with automatic visualizations and AI-generated summaries.
            </p>

            <div className="flex flex-wrap justify-center gap-6 mb-16">
              <button
                onClick={onOpenChat}
                className="px-10 py-4 bg-gradient-to-r from-[#14b8a6] to-[#0ea5e9] text-white rounded-2xl font-bold flex items-center space-x-3 hover:scale-105 transition-all shadow-xl shadow-[#14b8a6]/20 group"
              >
                <span className="text-lg">{isLoggedIn ? 'Back to Analysis' : 'GENERATE NOW'}</span>
                <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </button>
            </div>

            <div className="flex flex-wrap justify-center gap-4">
              <div className="flex items-center space-x-2 bg-[var(--bg-secondary)] backdrop-blur-sm px-6 py-3 rounded-2xl border border-[var(--border-color)] shadow-sm">
                <TrendingUp className="w-5 h-5 text-[#14b8a6]" />
                <span className="text-sm font-medium text-[var(--text-secondary)]">Trend Analysis</span>
              </div>
              <div className="flex items-center space-x-2 bg-[var(--bg-secondary)] backdrop-blur-sm px-6 py-3 rounded-2xl border border-[var(--border-color)] shadow-sm">
                <BarChart3 className="w-5 h-5 text-[#0ea5e9]" />
                <span className="text-sm font-medium text-[var(--text-secondary)]">Custom Reports</span>
              </div>
              <div className="flex items-center space-x-2 bg-[var(--bg-secondary)] backdrop-blur-sm px-6 py-3 rounded-2xl border border-[var(--border-color)] shadow-sm">
                <PieChart className="w-5 h-5 text-[#14b8a6]" />
                <span className="text-sm font-medium text-[var(--text-secondary)]">Data Visualization</span>
              </div>
            </div>
          </div>
        </div>

        <div ref={workflowRef} className="py-24 relative z-10">
          <div className="max-w-7xl mx-auto px-6 text-center mb-16">
            <h2 className="text-4xl md:text-5xl font-black text-[var(--text-primary)] mb-4 tracking-tighter">
              {renderAnimatedLetters("Intelligent ", 0.1, workflowRevealKey)}
              <span className="text-[#14b8a6]">{renderAnimatedLetters("Workflow", 0.3, workflowRevealKey)}</span>
            </h2>
            <p className="text-[var(--text-secondary)] font-medium max-w-2xl mx-auto">
              From raw data to executive insights in four automated phases.
            </p>
          </div>
          <WorkflowVisualizer />
        </div>

        <LandingSections />

        {!isLoggedIn && (
          <div className="pb-32 text-center relative z-10">
            <div className="absolute top-0 left-1/2 -translate-x-1/2 w-1/2 h-1 bg-gradient-to-r from-transparent via-[#14b8a6]/20 to-transparent"></div>
            <button
              onClick={() => onOpenChat?.()}
              className="px-16 py-6 bg-gradient-to-r from-[#14b8a6] to-[#0ea5e9] text-white rounded-3xl font-black text-2xl hover:scale-105 transition-all shadow-[0_20px_50px_rgba(20,184,166,0.3)]"
            >
              GENERATE NOW
            </button>
          </div>
        )}
      </div>
    );
  }

  return (
    <>
      <div className="h-[calc(100vh-5rem)] flex transition-colors duration-300 overflow-hidden bg-transparent">
        {/* Sidebar */}
        <div className="w-72 bg-[var(--bg-secondary)] border-r border-[var(--border-color)] flex flex-col relative overflow-hidden backdrop-blur-md bg-opacity-80">
          <div className="absolute inset-0 bg-data-pattern opacity-10 pointer-events-none"></div>
          <div className="relative p-6 border-b border-[var(--border-color)]">
            <button
              onClick={handleNewChat}
              className="w-full flex items-center justify-center space-x-3 px-6 py-4 bg-gradient-to-r from-[#14b8a6] to-[#0ea5e9] text-white rounded-2xl hover:scale-[1.02] transition-all shadow-lg shadow-[#14b8a6]/20 font-bold"
            >
              <Plus className="w-5 h-5" />
              <span>New Analysis</span>
            </button>
          </div>

          <div className="flex-1 overflow-y-auto py-4 space-y-2 px-3 scrollbar-chat relative">
            <div className="px-3 mb-2">
              <h3 className="text-[10px] font-black text-gray-500 uppercase tracking-[0.2em] mb-4">Recent Conversations</h3>
              {previousChats.map((chat) => (
                <button
                  key={chat.id}
                  onClick={() => setSelectedChatId(chat.id)}
                  className={`w-full text-left p-4 rounded-2xl transition-all mb-2 group relative overflow-hidden ${selectedChatId === chat.id
                    ? 'bg-[#14b8a6]/10 border border-[#14b8a6]/30 shadow-sm'
                    : 'hover:bg-white/5 border border-transparent'
                    }`}
                >
                  <div className="flex items-start space-x-3">
                    <MessageSquare className={`w-4 h-4 mt-1 transition-colors ${selectedChatId === chat.id ? 'text-[#14b8a6]' : 'text-gray-500 group-hover:text-gray-400'}`} />
                    <div className="flex-1 min-w-0">
                      {editingChatId === chat.id ? (
                        <input
                          autoFocus
                          className="bg-transparent border-b border-[#14b8a6] text-[13px] font-bold text-[var(--text-primary)] w-full focus:outline-none"
                          value={editingTitle}
                          onChange={(e) => setEditingTitle(e.target.value)}
                          onBlur={() => handleRenameChat(chat.id, editingTitle)}
                          onKeyPress={(e) => e.key === 'Enter' && handleRenameChat(chat.id, editingTitle)}
                        />
                      ) : (
                        <div className="flex items-center justify-between">
                          <p className={`text-[13px] font-bold truncate transition-colors ${selectedChatId === chat.id ? 'text-[var(--text-primary)]' : 'text-gray-500 group-hover:text-gray-400'}`}>
                            {chat.title}
                          </p>
                          <div className={`flex transition-opacity duration-200 ${selectedChatId === chat.id || 'opacity-0 group-hover:opacity-100'}`}>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                setEditingChatId(chat.id);
                                setEditingTitle(chat.title);
                              }}
                              className="p-1 hover:bg-white/10 rounded transition-all ml-1"
                              title="Rename chat"
                            >
                              <Edit2 className="w-3 h-3 text-[#14b8a6]" />
                            </button>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                setDeleteChatId(chat.id);
                                setShowDeleteModal(true);
                              }}
                              className="p-1 hover:bg-red-500/20 rounded transition-all ml-1"
                              title="Delete chat"
                            >
                              <Trash2 className="w-3 h-3 text-red-400" />
                            </button>
                          </div>
                        </div>
                      )}
                      <div className="flex items-center mt-1 space-x-2">
                        <Clock className="w-3 h-3 text-gray-600" />
                        <span className="text-[10px] text-gray-600 font-medium">
                          {new Date(chat.created_at).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Main Chat Area */}
        <div className="flex-1 flex flex-col relative bg-transparent">
          <div ref={chatContainerRef} className="flex-1 overflow-y-auto p-8 scrollbar-chat relative">
            <div className="max-w-4xl mx-auto space-y-8">
              {messages.length === 0 && (
                <div className="flex flex-col items-center justify-center h-full py-20 text-center relative z-10">
                  <div className="w-20 h-20 bg-[var(--bg-secondary)] rounded-3xl flex items-center justify-center mb-6 shadow-xl border border-[var(--border-color)]">
                    <Sparkles className="w-10 h-10 text-[#14b8a6]" />
                  </div>
                  <h2 className="text-2xl font-black text-[var(--text-primary)] mb-2">Ready to analyze?</h2>
                  <p className="text-[var(--text-secondary)] max-w-sm">Ask a question about your data or upload a file to get started.</p>
                </div>
              )}
              {messages.map((message) => (
                <div key={message.id} className={`flex ${message.is_user ? 'justify-end' : 'justify-start'} animate-in fade-in slide-in-from-bottom-2 duration-300`}>
                  <div
                    className={`max-w-2xl px-6 py-4 rounded-3xl ${message.is_user
                      ? 'bg-gradient-to-r from-[#14b8a6] to-[#0ea5e9] text-white rounded-tr-none shadow-xl shadow-[#14b8a6]/10'
                      : 'bg-[var(--bg-secondary)] border border-[var(--border-color)] text-[var(--text-primary)] rounded-tl-none shadow-sm'
                      }`}
                  >
                    <p className="text-[15px] leading-relaxed font-medium">{message.text}</p>

                    {message.chartData && (
                      <AIVisualization
                        data={message.chartData}
                        type={message.chartType || 'bar'}
                        title={message.chartTitle || message.text || 'Intelligence Report'}
                        explanation={message.analysis || ''}
                        image_base64={message.image_base64}
                        onTitleChange={(newTitle) => handleUpdateChartTitle(message.id, newTitle)}
                      />
                    )}

                    {!message.chartData && message.analysis && (
                      <div className="mt-4 p-4 bg-white/5 border border-white/10 rounded-2xl">
                        <p className="text-xs font-black uppercase tracking-widest mb-2 flex items-center text-[#14b8a6]">
                          <Sparkles className="w-3 h-3 mr-2" /> AI Analysis
                        </p>
                        <p className="text-[13px] leading-relaxed text-gray-400 font-light italic">{message.analysis}</p>
                      </div>
                    )}

                    {message.attachment && (
                      <div className="mt-4 p-3 bg-white/5 rounded-2xl border border-white/5">
                        {message.attachment.type.startsWith('image/') ? (
                          <img src={message.attachment.url} alt={message.attachment.name} className="max-w-full h-auto rounded-xl" />
                        ) : (
                          <div className="flex items-center space-x-3 p-2">
                            <div className="p-2 bg-white/10 rounded-lg">
                              <FileText className="w-5 h-5 text-gray-300" />
                            </div>
                            <span className="text-sm font-bold text-gray-300 underline">{message.attachment.name}</span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="p-8 relative">
            <div className="max-w-4xl mx-auto">
              <div className="relative group">
                <div className="absolute inset-0 bg-gradient-to-r from-[#14b8a6]/20 to-[#0ea5e9]/20 rounded-3xl blur-xl opacity-0 group-hover:opacity-100 transition-opacity"></div>
                <div className="relative bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-3xl shadow-2xl overflow-hidden backdrop-blur-xl">
                  <div className="flex items-center p-2">
                    <button
                      onClick={() => fileInputRef.current?.click()}
                      className="p-4 text-gray-500 hover:text-[#14b8a6] transition-colors"
                      title="Upload file"
                    >
                      <Paperclip className="w-5 h-5" />
                    </button>
                    <input
                      type="file"
                      ref={fileInputRef}
                      onChange={handleFileUpload}
                      className="hidden"
                      accept=".csv,.xlsx,.xls,.json"
                    />
                    <textarea
                      rows={1}
                      value={inputMessage}
                      onChange={(e) => setInputMessage(e.target.value)}
                      onKeyDown={handleKeyPress}
                      placeholder="Ask anything about your data..."
                      className="flex-1 bg-transparent border-none focus:ring-0 text-[var(--text-primary)] placeholder-gray-500 py-4 px-2 resize-none text-[15px] font-medium"
                    />
                    <div className="flex items-center space-x-2 px-2">
                      <button
                        onClick={startVoiceRecognition}
                        className={`p-3 rounded-2xl transition-all ${isListening ? 'bg-red-500 text-white animate-pulse' : 'text-gray-500 hover:bg-white/5 hover:text-[#0ea5e9]'
                          }`}
                        title="Voice input"
                      >
                        <Mic className="w-5 h-5" />
                      </button>
                      <button
                        onClick={handleSendMessage}
                        disabled={!inputMessage.trim()}
                        className={`p-3 rounded-2xl transition-all ${inputMessage.trim()
                          ? 'bg-gradient-to-r from-[#14b8a6] to-[#0ea5e9] text-white shadow-lg shadow-[#14b8a6]/20'
                          : 'bg-gray-800 text-gray-600 cursor-not-allowed'
                          }`}
                      >
                        <Send className="w-5 h-5" />
                      </button>
                    </div>
                  </div>
                </div>
              </div>
              <p className="text-center mt-4 text-[10px] text-gray-600 font-bold uppercase tracking-[0.2em]">
                AI-Powered Analytics Engine • Secure Data Processing
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Delete Chat Modal */}
      {showDeleteModal && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <div className="bg-[var(--bg-secondary)] border border-[var(--border-color)] rounded-[2.5rem] p-8 max-w-sm w-full shadow-2xl animate-in zoom-in-95 duration-200">
            <div className="w-16 h-16 bg-red-500/10 rounded-2xl flex items-center justify-center mb-6 mx-auto">
              <AlertTriangle className="w-8 h-8 text-red-500" />
            </div>
            <h3 className="text-xl font-bold text-center text-[var(--text-primary)] mb-2">Delete Conversation?</h3>
            <p className="text-gray-500 text-center text-sm mb-8 leading-relaxed">This action cannot be undone. All messages and visualizations will be permanently removed.</p>
            <div className="grid grid-cols-2 gap-4">
              <button
                onClick={() => setShowDeleteModal(false)}
                className="py-4 bg-white/5 border border-white/10 rounded-2xl text-[var(--text-primary)] text-xs font-black uppercase tracking-widest hover:bg-white/10 transition-all"
              >
                Cancel
              </button>
              <button
                onClick={handleDeleteChat}
                className="py-4 bg-red-500 text-white rounded-2xl text-xs font-black uppercase tracking-widest hover:bg-red-600 transition-all shadow-lg shadow-red-500/20"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
