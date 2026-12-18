
import { useState } from 'react'
import {
  BookOpen,
  GraduationCap,
  Menu,
  MessageSquare,
  Plus,
  Send,
  Settings,
  Sparkles,
  X,
} from 'lucide-react'
import './App.css'

const suggestions = [
  {
    icon: GraduationCap,
    title: 'Admission requirements',
    description: 'What are the admission requirements at MUST?',
  },
  {
    icon: BookOpen,
    title: 'Tuition and fees',
    description: 'What are the tuition fees for undergraduate students?',
  },
  {
    icon: MessageSquare,
    title: 'Student accommodation',
    description: 'What accommodation facilities are available?',
  },
]

function App() {
  const [question, setQuestion] = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const handleSubmit = (event) => {
    event.preventDefault()

    if (!question.trim()) return

    // We will connect this action to the FastAPI chat endpoint next.
    alert('The chatbot interface is ready. Backend integration is our next step.')
  }

  const handleSuggestion = (text) => {
    setQuestion(text)
  }

  return (
    <div className="app-container">
      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside className={`sidebar ${sidebarOpen ? 'sidebar-open' : ''}`}>
        <div className="sidebar-header">
          <div className="brand">
            <div className="brand-icon">
              <GraduationCap size={23} />
            </div>

            <div>
              <h2>MUST AI</h2>
              <span>University Assistant</span>
            </div>
          </div>

          <button
            className="icon-button close-sidebar"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close sidebar"
          >
            <X size={20} />
          </button>
        </div>

        <button className="new-chat-button" onClick={() => setQuestion('')}>
          <Plus size={19} />
          <span>New conversation</span>
        </button>

        <div className="history-section">
          <p className="section-label">YOUR CONVERSATIONS</p>

          <div className="history-empty">
            <MessageSquare size={18} />
            <span>Your conversations will appear here.</span>
          </div>
        </div>

        <div className="sidebar-bottom">
          <div className="university-card">
            <GraduationCap size={19} />
            <div>
              <strong>Mbeya University</strong>
              <span>of Science and Technology</span>
            </div>
          </div>

          <button className="settings-button">
            <Settings size={18} />
            <span>Settings</span>
          </button>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="icon-button menu-button"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar"
            >
              <Menu size={22} />
            </button>

            <div>
              <h3>MUST AI Assistant</h3>
              <span className="online-status">
                <span className="status-dot" />
                University knowledge assistant
              </span>
            </div>
          </div>

          <div className="topbar-badge">
            <Sparkles size={15} />
            <span>AI Powered</span>
          </div>
        </header>

        <section className="chat-area">
          <div className="welcome-content">
            <div className="welcome-icon">
              <GraduationCap size={34} />
            </div>

            <p className="welcome-eyebrow">WELCOME TO MUST AI</p>

            <h1>
              Your university,
              <span> your assistant.</span>
            </h1>

            <p className="welcome-description">
              Ask questions about Mbeya University of Science and Technology.
              Get helpful answers based on available university documents.
            </p>

            <div className="suggestions">
              <p className="suggestions-heading">
                <Sparkles size={16} />
                Suggested questions
              </p>

              <div className="suggestion-grid">
                {suggestions.map((item) => {
                  const Icon = item.icon

                  return (
                    <button
                      className="suggestion-card"
                      key={item.title}
                      onClick={() => handleSuggestion(item.description)}
                    >
                      <div className="suggestion-icon">
                        <Icon size={19} />
                      </div>

                      <div className="suggestion-text">
                        <strong>{item.title}</strong>
                        <span>{item.description}</span>
                      </div>
                    </button>
                  )
                })}
              </div>
            </div>
          </div>
        </section>

        <footer className="composer-section">
          <form className="composer" onSubmit={handleSubmit}>
            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask anything about MUST..."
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
              className="send-button"
              disabled={!question.trim()}
              aria-label="Send message"
            >
              <Send size={19} />
            </button>
          </form>

          <p className="disclaimer">
            MUST AI Assistant can make mistakes. Verify important information
            using official university documents.
          </p>
        </footer>
      </main>
    </div>
  )
}

export default App
