import { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader2 } from 'lucide-react';
import axios from 'axios';
import AppointmentConfirmation from './AppointmentConfirmation';

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: "Hello! I'm here to help you schedule an appointment with Dr. Sarah Johnson. What brings you in today?",
      timestamp: new Date().toISOString()
    }
  ]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [confirmedAppointment, setConfirmedAppointment] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async (e) => {
    e.preventDefault();
    
    if (!inputMessage.trim()) return;

    // Add user message to chat
    const userMessage = {
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      // Send message to backend
      const response = await axios.post('/api/chat', {
        message: inputMessage,
        conversation_id: conversationId
      });

      // Update conversation ID if new
      if (!conversationId && response.data.conversation_id) {
        setConversationId(response.data.conversation_id);
      }

      // Add assistant response to chat
      const assistantMessage = {
        role: 'assistant',
        content: response.data.response,
        timestamp: new Date().toISOString(),
        context: response.data.context
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Check if appointment was confirmed (look for confirmation code in response)
      if (response.data.response.includes('confirmation code')) {
        // Extract confirmation details
        const confirmationMatch = response.data.response.match(/confirmation code is: ([A-Z0-9-]+)/);
        if (confirmationMatch) {
          setConfirmedAppointment({
            confirmationCode: confirmationMatch[1],
            details: response.data.response
          });
        }
      }

    } catch (error) {
      console.error('Error sending message:', error);
      
      const errorMessage = {
        role: 'assistant',
        content: "I apologize, but I'm having trouble connecting to the server. Please try again or call us at (555) 123-4567.",
        timestamp: new Date().toISOString(),
        isError: true
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const formatMessage = (content) => {
    // Replace newlines with line breaks
    return content.split('\n').map((line, i) => (
      <span key={i}>
        {line}
        {i < content.split('\n').length - 1 && <br />}
      </span>
    ));
  };

  const resetConversation = () => {
    setMessages([
      {
        role: 'assistant',
        content: "Hello! I'm here to help you schedule an appointment with Dr. Sarah Johnson. What brings you in today?",
        timestamp: new Date().toISOString()
      }
    ]);
    setConversationId(null);
    setConfirmedAppointment(null);
  };

  return (
    <div className="bg-white rounded-2xl shadow-2xl overflow-hidden flex flex-col" style={{ height: '600px' }}>
      {/* Chat Header */}
      <div className="bg-gradient-to-r from-blue-600 to-indigo-600 px-6 py-4 text-white">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="bg-white/20 p-2 rounded-full">
              <Bot size={24} />
            </div>
            <div>
              <h2 className="text-xl font-semibold">Appointment Assistant</h2>
              <p className="text-sm text-blue-100">
                {conversationId ? 'Active conversation' : 'Start a conversation'}
              </p>
            </div>
          </div>
          {conversationId && (
            <button
              onClick={resetConversation}
              className="text-sm bg-white/20 hover:bg-white/30 px-3 py-1 rounded-full transition"
            >
              New Chat
            </button>
          )}
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-gray-50">
        {messages.map((message, index) => (
          <div
            key={index}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`flex items-start space-x-2 max-w-[80%] ${
                message.role === 'user' ? 'flex-row-reverse space-x-reverse' : ''
              }`}
            >
              {/* Avatar */}
              <div
                className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                  message.role === 'user'
                    ? 'bg-blue-600'
                    : message.isError
                    ? 'bg-red-500'
                    : 'bg-indigo-600'
                }`}
              >
                {message.role === 'user' ? (
                  <User size={16} className="text-white" />
                ) : (
                  <Bot size={16} className="text-white" />
                )}
              </div>

              {/* Message Bubble */}
              <div
                className={`px-4 py-3 rounded-2xl ${
                  message.role === 'user'
                    ? 'bg-blue-600 text-white rounded-tr-none'
                    : message.isError
                    ? 'bg-red-50 text-red-800 rounded-tl-none'
                    : 'bg-white text-gray-800 rounded-tl-none shadow-md'
                }`}
              >
                <div className="text-sm whitespace-pre-wrap">
                  {formatMessage(message.content)}
                </div>
                <div
                  className={`text-xs mt-1 ${
                    message.role === 'user' ? 'text-blue-100' : 'text-gray-400'
                  }`}
                >
                  {new Date(message.timestamp).toLocaleTimeString('en-US', {
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </div>
              </div>
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="flex justify-start">
            <div className="flex items-center space-x-2 bg-white px-4 py-3 rounded-2xl rounded-tl-none shadow-md">
              <Loader2 size={16} className="animate-spin text-indigo-600" />
              <span className="text-sm text-gray-600">Typing...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Confirmed Appointment Display */}
      {confirmedAppointment && (
        <AppointmentConfirmation appointment={confirmedAppointment} />
      )}

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 px-6 py-4">
        <form onSubmit={sendMessage} className="flex space-x-3">
          <input
            type="text"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            placeholder="Type your message..."
            disabled={isLoading}
            className="flex-1 px-4 py-3 border border-gray-300 rounded-full focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed text-gray-900"
          />
          <button
            type="submit"
            disabled={isLoading || !inputMessage.trim()}
            className="bg-blue-600 text-white px-6 py-3 rounded-full hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition flex items-center space-x-2"
          >
            <Send size={18} />
            <span>Send</span>
          </button>
        </form>

        <div className="mt-3 text-center">
          <p className="text-xs text-gray-500">
            Need immediate assistance? Call us at{' '}
            <a href="tel:555-123-4567" className="text-blue-600 hover:underline">
              (555) 123-4567
            </a>
          </p>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;
