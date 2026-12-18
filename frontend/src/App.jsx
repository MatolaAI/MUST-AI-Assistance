
import { useState } from 'react'
import {
  GraduationCap,
  MessageCircle,
  Send,
  X,
  Minus,
  Sparkles,
  User,
  Bot,
  FileText,
} from 'lucide-react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000/api/v1/chat'

const suggestions = [
  'What are the admission requirements at MUST?',
  'What are the tuition fees for undergraduate students?',
  'What accommodation facilities are available?',
]

function App() {
  const [isOpen, setIsOpen] = useState(false)
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)

  const handleSubmit = async (event) => {
    event.preventDefault()

    const text = question.trim()

    if (!text || isLoading) return

    const userMessageId = Date.now()
    const assistantMessageId = userMessageId + 1

    // Display the user's message immediately.
    setMessages((previous) => [
      ...previous,
      {
        id: userMessageId,
        text,
        sender: 'user',
      },
      {
        id: assistantMessageId,
        text: 'Searching MUST documents and preparing your answer...',
        sender: 'bot',
        loading: true,
      },
    ])

    setQuestion('')
    setIsLoading(true)

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: text,
          top_k: 4,
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Something went wrong. Please try again.'
        )
      }

      if (!data.success || !data.answer) {
        throw new Error('The backend returned an invalid response.')
      }

      // Replace the loading message with the real AI response.
      setMessages((previous) =>
        previous.map((message) =>
          message.id === assistantMessageId
            ? {
                ...message,
                text: data.answer,
                sources: data.sources || [],
                loading: false,
              }
            : message
        )
      )
    } catch (error) {
      console.error('Chat API error:', error)

      setMessages((previous) =>
        previous.map((message) =>
          message.id === assistantMessageId
            ? {
                ...message,
                text: error.message.includes('Failed to fetch')
                  ? 'Unable to connect to MUST AI server. Please make sure the FastAPI backend is running.'
                  : error.message,
                loading: false,
                isError: true,
              }
            : message
        )
      )
    } finally {
      setIsLoading(false)
    }
  }

  const startNewConversation = () => {
    if (isLoading) return

    setMessages([])
    setQuestion('')
  }

  return (
    <>
      {isOpen && (
        <section className="chat-widget" aria-label="MUST AI chatbot">
          <header className="chat-header">
            <div className="chat-brand">
              <div className="chat-logo">
                <GraduationCap size={25} />
              </div>

              <div className="chat-brand-text">
                <h2>MUST AI Assistant</h2>
                <span>
                  <span className="online-dot" />
                  University Assistant
                </span>
              </div>
            </div>

            <div className="chat-header-actions">
              <button
                onClick={startNewConversation}
                disabled={isLoading}
                aria-label="New conversation"
                title="New conversation"
              >
                <Sparkles size={18} />
              </button>

              <button
                onClick={() => setIsOpen(false)}
                aria-label="Minimize chat"
                title="Minimize"
              >
                <Minus size={21} />
              </button>

              <button
                onClick={() => setIsOpen(false)}
                aria-label="Close chat"
                title="Close"
              >
                <X size={20} />
              </button>
            </div>
          </header>

          <main className="chat-messages">
            {messages.length === 0 && (
              <>
                <div className="message-row bot-row">
                  <div className="message-avatar bot-avatar">
                    <Bot size={19} />
                  </div>

                  <div className="message-content">
                    <div className="message-bubble bot-bubble">
                      Hello! Welcome to MUST AI Assistant. I am here to help
                      you with information about Mbeya University of Science
                      and Technology.
                    </div>
                    <span className="message-time">
                      MUST AI Assistant
                    </span>
                  </div>
                </div>

                <div className="quick-questions">
                  <p>Here are some things you can ask me:</p>

                  {suggestions.map((item) => (
                    <button
                      key={item}
                      onClick={() => setQuestion(item)}
                    >
                      {item}
                    </button>
                  ))}
                </div>
              </>
            )}

            {messages.map((message) => (
              <div
                className={`message-row ${
                  message.sender === 'user' ? 'user-row' : 'bot-row'
                }`}
                key={message.id}
              >
                {message.sender === 'bot' && (
                  <div className="message-avatar bot-avatar">
                    <Bot size={19} />
                  </div>
                )}

                <div className="message-content">
                  <div
                    className={`message-bubble ${
                      message.sender === 'user'
                        ? 'user-bubble'
                        : 'bot-bubble'
                    } ${message.isError ? 'error-bubble' : ''}`}
                  >
                    {message.loading && (
                      <span className="loading-indicator">
                        <span />
                        <span />
                        <span />
                      </span>
                    )}

                    {message.text}
                  </div>

                  <span className="message-time">
                    {message.sender === 'user' ? 'You' : 'MUST AI Assistant'}
                  </span>

                  {message.sources?.length > 0 && (
                    <div className="message-sources">
                      <p>
                        <FileText size={14} />
                        Sources
                      </p>

                      {message.sources.map((source, index) => (
                        <div
                          className="source-item"
                          key={`${source.document}-${source.page}-${index}`}
                        >
                          <span>{source.document}</span>
                          <span>Page {source.page}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {message.sender === 'user' && (
                  <div className="message-avatar user-avatar">
                    <User size={19} />
                  </div>
                )}
              </div>
            ))}
          </main>

          <footer className="chat-footer">
            <form className="chat-input-form" onSubmit={handleSubmit}>
              <textarea
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="Type your question..."
                rows={1}
                disabled={isLoading}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault()
                    handleSubmit(event)
                  }
                }}
              />

              <button
                type="submit"
                disabled={!question.trim() || isLoading}
                aria-label="Send message"
              >
                <Send size={19} />
              </button>
            </form>

            <p className="chat-disclaimer">
              AI can make mistakes. Verify important information using
              official MUST documents.
            </p>
          </footer>
        </section>
      )}

      <button
        className={`chat-launcher ${isOpen ? 'launcher-open' : ''}`}
        onClick={() => setIsOpen(!isOpen)}
        aria-label={isOpen ? 'Close MUST AI chat' : 'Open MUST AI chat'}
      >
        {isOpen ? <X size={27} /> : <MessageCircle size={29} />}
        {!isOpen && <span className="launcher-dot" />}
      </button>
    </>
  )
}

export default App
