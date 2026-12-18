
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
} from 'lucide-react'
import './App.css'

const suggestions = [
  'What are the admission requirements at MUST?',
  'What are the tuition fees for undergraduate students?',
  'What accommodation facilities are available?',
]

function App() {
  const [isOpen, setIsOpen] = useState(false)
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])

  const handleSubmit = (event) => {
    event.preventDefault()

    const text = question.trim()
    if (!text) return

    setMessages((previous) => [
      ...previous,
      { id: Date.now(), text, sender: 'user' },
    ])

    setQuestion('')
    
    // We will connect this to the FastAPI backend next.
  }

  const startNewConversation = () => {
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
            <div className="message-row bot-row">
              <div className="message-avatar bot-avatar">
                <Bot size={19} />
              </div>

              <div className="message-content">
                <div className="message-bubble bot-bubble">
                  Hello! Welcome to MUST AI Assistant. I am here to help you
                  with information about Mbeya University of Science and
                  Technology.
                </div>
                <span className="message-time">MUST AI Assistant</span>
              </div>
            </div>

            {messages.length === 0 && (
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
            )}

            {messages.map((message) => (
              <div className="message-row user-row" key={message.id}>
                <div className="message-content">
                  <div className="message-bubble user-bubble">
                    {message.text}
                  </div>
                  <span className="message-time">You</span>
                </div>

                <div className="message-avatar user-avatar">
                  <User size={19} />
                </div>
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
                onKeyDown={(event) => {
                  if (event.key === 'Enter' && !event.shiftKey) {
                    event.preventDefault()
                    handleSubmit(event)
                  }
                }}
              />

              <button
                type="submit"
                disabled={!question.trim()}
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
