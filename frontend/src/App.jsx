import React, { useState, useEffect } from 'react'

const API_BASE = "http://127.0.0.1:8000/api"

// Sample templates for 1-click demo seeding
const DEMO_TEMPLATES = [
  {
    name: "SkillShare Pro",
    desc: "An EdTech platform for students to learn software coding via 1-on-1 cohort classes. It charges a yearly subscription fee of $150. All classes are hosted live on Zoom and students submit their code repositories for manual review."
  },
  {
    name: "SafeSave App",
    desc: "A FinTech budgeting app that automatically links all your credit cards and bank accounts to categorize expenses. It charges $10/month. Users have to authenticate their bank credentials via standard login boxes inside our dashboard."
  }
];

function App() {
  const [activeView, setActiveView] = useState("pitch") // pitch | band | dashboard
  const [loading, setLoading] = useState(false)
  
  // Pitch Form State
  const [pitchName, setPitchName] = useState("")
  const [pitchDesc, setPitchDesc] = useState("")
  
  // App Execution State
  const [productId, setProductId] = useState("")
  const [productData, setProductData] = useState(null)
  
  // Band Room State
  const [selectedObjId, setSelectedObjId] = useState("")
  const [feedbackText, setFeedbackText] = useState("")
  const [sendingFeedback, setSendingFeedback] = useState(false)

  // Load Dashboard Data
  const loadDashboardData = async (prodId) => {
    try {
      const res = await fetch(`${API_BASE}/products/${prodId}/dashboard`)
      if (res.ok) {
        const data = await res.json()
        setProductData(data)
        // Set first objection as active if none selected
        if (data.objections && data.objections.length > 0 && !selectedObjId) {
          setSelectedObjId(data.objections[0].id)
        }
      }
    } catch (err) {
      console.error("Error loading dashboard data", err)
    }
  }

  // Submit Pitch
  const handlePitchSubmit = async (e) => {
    e.preventDefault()
    if (!pitchName || !pitchDesc) return
    
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/products`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: pitchName, description: pitchDesc })
      })
      if (res.ok) {
        const data = await res.json()
        setProductId(data.product_id)
        
        // Wait a small delay to simulate analysis, then pull dashboard and switch views
        await loadDashboardData(data.product_id)
        setActiveView("band")
      }
    } catch (err) {
      console.error("Error submitting pitch", err)
      alert("Failed to submit. Is the backend FastAPI running?")
    } finally {
      setLoading(false)
    }
  }

  // Apply Demo Template
  const handleApplyTemplate = (tpl) => {
    setPitchName(tpl.name)
    setPitchDesc(tpl.desc)
  }

  // Submit Feedback (Round 2)
  const handleFeedbackSubmit = async (e) => {
    e.preventDefault()
    if (!feedbackText.trim() || !selectedObjId || sendingFeedback) return

    setSendingFeedback(true)
    try {
      const res = await fetch(`${API_BASE}/products/${productId}/feedback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          founder_action: feedbackText,
          objection_id: selectedObjId
        })
      })
      if (res.ok) {
        // Refresh dashboard data
        await loadDashboardData(productId)
        setFeedbackText("")
      }
    } catch (err) {
      console.error("Error submitting feedback", err)
    } finally {
      setSendingFeedback(false)
    }
  }

  // Refresh dashboard periodically if viewing dashboard or band room
  useEffect(() => {
    if (productId) {
      const interval = setInterval(() => {
        loadDashboardData(productId)
      }, 5000)
      return () => clearInterval(interval)
    }
  }, [productId, selectedObjId])

  // Helper for status dot
  const getStatusClass = (status) => {
    if (status === "ACTIVE") return "status-dot-active"
    if (status === "MITIGATED") return "status-dot-mitigated"
    return "status-dot-resolved"
  }

  return (
    <div className="app-container">
      {/* Header Navigation */}
      <header className="header-nav">
        <div className="logo-container">
          <div className="logo-badge">BAND</div>
          <div className="logo-text">AI Pre-Launch Risk Discovery</div>
        </div>
        
        {productId && (
          <nav className="nav-links">
            <button 
              className={`nav-button ${activeView === 'pitch' ? 'active' : ''}`}
              onClick={() => setActiveView("pitch")}
            >
              New Pitch
            </button>
            <button 
              className={`nav-button ${activeView === 'band' ? 'active' : ''}`}
              onClick={() => setActiveView("band")}
            >
              Band Room
            </button>
            <button 
              className={`nav-button ${activeView === 'dashboard' ? 'active' : ''}`}
              onClick={() => setActiveView("dashboard")}
            >
              Risk Analytics
            </button>
          </nav>
        )}
      </header>

      {/* Main Content Area */}
      <main className="main-content">
        
        {/* VIEW 1: Pitch Submission */}
        {activeView === "pitch" && (
          <div className="pitch-view glass-card">
            {loading ? (
              <div className="loading-overlay">
                <div className="spinner"></div>
                <h3 style={{fontWeight: 600}}>AI Agents Collaborating on BAND...</h3>
                <p style={{color: "var(--text-medium)", fontSize: "0.9rem", textAlign: "center"}}>
                  Generating objections, scanning local competitor reviews, creating BAND posts, and conducting Round 1 agent debate.
                </p>
              </div>
            ) : (
              <>
                <div className="pitch-header">
                  <h1 className="pitch-title">Stress-Test Your Startup Idea</h1>
                  <p className="pitch-subtitle">
                    Submit your pitch description. Our specialized AI Agents will formulate risk-based objections, debate on BAND, and challenge your assumptions.
                  </p>
                </div>

                {/* 1-Click Templates */}
                <div style={{marginBottom: '2rem'}}>
                  <p style={{fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 700, textTransform: 'uppercase', marginBottom: '0.5rem'}}>
                    Quick Seed Templates (Hackathon Demo)
                  </p>
                  <div style={{display: 'flex', gap: '1rem'}}>
                    {DEMO_TEMPLATES.map((tpl, idx) => (
                      <button
                        key={idx}
                        type="button"
                        className="nav-button"
                        style={{fontSize: '0.85rem', background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border-muted)', borderRadius: '6px', flex: 1, textAlign: 'left', padding: '0.75rem'}}
                        onClick={() => handleApplyTemplate(tpl)}
                      >
                        <strong>{tpl.name}</strong>
                        <div style={{fontSize: '0.75rem', color: 'var(--text-muted)', overflow: 'hidden', textOverflow: 'ellipsis', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical'}}>
                          {tpl.desc}
                        </div>
                      </button>
                    ))}
                  </div>
                </div>

                <form onSubmit={handlePitchSubmit}>
                  <div className="form-group">
                    <label className="form-label" htmlFor="pitch-name">Product Name</label>
                    <input 
                      type="text" 
                      id="pitch-name"
                      className="form-input" 
                      placeholder="e.g., SkillShare Pro" 
                      value={pitchName}
                      onChange={(e) => setPitchName(e.target.value)}
                      required
                    />
                  </div>

                  <div className="form-group">
                    <label className="form-label" htmlFor="pitch-desc">Pitch Description</label>
                    <textarea 
                      id="pitch-desc"
                      className="form-textarea" 
                      placeholder="Describe your product core value, target market, and pricing strategy..."
                      value={pitchDesc}
                      onChange={(e) => setPitchDesc(e.target.value)}
                      required
                    />
                  </div>

                  <button type="submit" className="submit-btn" disabled={!pitchName || !pitchDesc}>
                    Initiate Hybrid Stress-Test
                  </button>
                </form>
              </>
            )}
          </div>
        )}

        {/* VIEW 2: Band Room Discussion */}
        {activeView === "band" && productData && (
          <div className="band-grid">
            
            {/* Sidebar Channels representing Objections */}
            <aside className="band-sidebar">
              <h3 className="sidebar-title">Active Risks (Threads)</h3>
              {productData.objections.map((obj) => (
                <button
                  key={obj.id}
                  className={`risk-item-btn ${selectedObjId === obj.id ? 'active' : ''}`}
                  onClick={() => setSelectedObjId(obj.id)}
                >
                  <div className="risk-badge-row">
                    <span className={`badge badge-${obj.severity.toLowerCase()}`}>{obj.severity}</span>
                    <span className={`status-dot ${getStatusClass(obj.status)}`}></span>
                  </div>
                  <span className="risk-item-title">{obj.title}</span>
                </button>
              ))}
            </aside>

            {/* Chat Board Area mirroring BAND */}
            {selectedObjId && (
              <div className="chat-container">
                {(() => {
                  const activeObj = productData.objections.find(o => o.id === selectedObjId);
                  if (!activeObj) return null;
                  
                  // Filter logs for selected objection
                  const threadLogs = productData.timeline.filter(log => log.category === activeObj.category);
                  
                  return (
                    <>
                      <div className="chat-header">
                        <div className="chat-header-info">
                          <h2 className="chat-header-title">{activeObj.title}</h2>
                          <p style={{color: "var(--text-medium)", fontSize: "0.8rem"}}>
                            {activeObj.description}
                          </p>
                        </div>
                        <a 
                          href={activeObj.band_link} 
                          target="_blank" 
                          rel="noreferrer" 
                          className="chat-header-link"
                        >
                          View Board Post ↗
                        </a>
                      </div>

                      {/* Timeline Comments representing debate */}
                      <div className="chat-messages">
                        
                        {/* Root Post on BAND */}
                        <div className="message-bubble">
                          <div className="avatar avatar-analyst">SYS</div>
                          <div className="message-body">
                            <div className="message-meta">
                              <span className="message-author">BAND SYSTEM</span>
                              <span className="message-badge">Root Post</span>
                            </div>
                            <div className="message-content" style={{background: 'rgba(255,255,255,0.01)', fontStyle: 'italic'}}>
                              <strong>OBJECTION INITIATED:</strong> {activeObj.description}
                            </div>
                          </div>
                        </div>

                        {threadLogs.map((log) => {
                          const isFounder = log.agent_name === "Founder";
                          const authorType = log.agent_name.toLowerCase().includes("agent") ? "Agent" : "Founder";
                          
                          // Avatar styling category
                          let avatarClass = "avatar-founder";
                          if (log.agent_name.toLowerCase().includes("price")) avatarClass = "avatar-price";
                          if (log.agent_name.toLowerCase().includes("trust")) avatarClass = "avatar-trust";
                          if (log.agent_name.toLowerCase().includes("convenience")) avatarClass = "avatar-conv";
                          
                          return (
                            <div 
                              key={log.id} 
                              className={`message-bubble ${isFounder ? 'message-bubble-founder' : ''}`}
                            >
                              <div className={`avatar ${avatarClass}`}>
                                {log.agent_name.substring(0, 2).toUpperCase()}
                              </div>
                              <div className="message-body">
                                <div className="message-meta">
                                  <span className="message-author">{log.agent_name}</span>
                                  <span className="message-badge">Round {log.round}</span>
                                </div>
                                <div className="message-content">
                                  {log.content}
                                </div>
                              </div>
                            </div>
                          );
                        })}

                      </div>

                      {/* Comment Input for Founder to reply */}
                      {activeObj.status === "ACTIVE" && (
                        <div className="chat-input-area">
                          <form onSubmit={handleFeedbackSubmit} className="input-container">
                            <textarea 
                              className="chat-input"
                              placeholder={`Propose a solution to mitigate this ${activeObj.category.toLowerCase()} risk...`}
                              value={feedbackText}
                              onChange={(e) => setFeedbackText(e.target.value)}
                              disabled={sendingFeedback}
                              required
                            />
                            <button 
                              type="submit" 
                              className="send-btn" 
                              disabled={!feedbackText.trim() || sendingFeedback}
                            >
                              {sendingFeedback ? "Analyzing..." : "Post Solution"}
                            </button>
                          </form>
                        </div>
                      )}
                    </>
                  );
                })()}

              </div>
            )}

          </div>
        )}

        {/* VIEW 3: Dashboard */}
        {activeView === "dashboard" && productData && (
          <div className="dashboard-grid">
            
            {/* Left Card: Launch Decision & Traffic Lights */}
            <div className={`glass-card decision-card ${
              productData.launch_decision === 'READY' ? 'decision-card-ready' : 
              (productData.launch_decision === 'NOT READY' ? 'decision-card-notready' : 'decision-card-caution')
            }`}>
              
              {/* Traffic Light Visualizer */}
              <div className="traffic-light-container">
                <div className={`light-dot light-dot-red ${productData.launch_decision === 'NOT READY' ? 'active' : ''}`}></div>
                <div className={`light-dot light-dot-yellow ${productData.launch_decision === 'LAUNCH WITH CAUTION' ? 'active' : ''}`}></div>
                <div className={`light-dot light-dot-green ${productData.launch_decision === 'READY' ? 'active' : ''}`}></div>
              </div>

              <span className="decision-label">Launch Readiness Decision</span>
              <h2 className={`decision-text ${
                productData.launch_decision === 'READY' ? 'decision-text-ready' : 
                (productData.launch_decision === 'NOT READY' ? 'decision-text-notready' : 'decision-text-caution')
              }`}>
                {productData.launch_decision}
              </h2>

              <div className="wri-metric">
                <span className="wri-value">{productData.weighted_risk_index}</span>
                <span className="wri-label">Weighted Risk Index (WRI)</span>
              </div>
            </div>

            {/* Right Side Panels: Matrix, Risks & Actions */}
            <div className="dashboard-details">
              
              {/* Risk Matrix Row */}
              <section className="matrix-grid">
                {Object.keys(productData.risk_matrix).map((key) => {
                  const m = productData.risk_matrix[key];
                  let sevClass = "badge-low";
                  if (m.severity === "HIGH") sevClass = "badge-high";
                  if (m.severity === "MEDIUM") sevClass = "badge-medium";
                  
                  return (
                    <div key={key} className="matrix-card">
                      <div className="matrix-card-header">
                        <span className="matrix-card-category">{key}</span>
                        <span className={`status-dot ${getStatusClass(m.status)}`}></span>
                      </div>
                      <h4 className="matrix-card-title">{m.title}</h4>
                      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem'}}>
                        <span className={`badge ${sevClass}`} style={{fontSize: '0.6rem'}}>{m.severity} RISK</span>
                        {m.mitigation_score > 0 && (
                          <span style={{fontSize: '0.7rem', color: 'var(--text-medium)', fontWeight: 'bold'}}>
                            Mitigated: {Math.round(m.mitigation_score * 100)}%
                          </span>
                        )}
                      </div>
                      
                      {/* Sub-points breakdown showing dynamic progress */}
                      <div style={{marginTop: '0.75rem', display: 'flex', flexDirection: 'column', gap: '0.35rem', borderTop: '1px solid var(--border-muted)', paddingTop: '0.5rem'}}>
                        {m.resolved_points && m.resolved_points.map((pt, idx) => (
                          <div key={idx} style={{fontSize: '0.7rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.25rem'}}>
                            <span style={{color: 'var(--color-success)'}}>✓</span>
                            <span style={{textDecoration: 'line-through'}}>{pt}</span>
                          </div>
                        ))}
                        {m.remaining_points && m.remaining_points.map((pt, idx) => (
                          <div key={idx} style={{fontSize: '0.7rem', color: 'var(--text-high)', display: 'flex', alignItems: 'center', gap: '0.25rem'}}>
                            <span style={{color: 'var(--color-danger)'}}>•</span>
                            <span>{pt}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </section>


              {/* Action Recommendations List */}
              <section className="glass-card bullet-list-card">
                <h3 className="panel-title">
                  <span style={{color: 'var(--color-primary)'}}>💡</span> Recommendations to Reduce WRI
                </h3>
                <div style={{display: 'flex', flexDirection: 'column', gap: '0.85rem'}}>
                  {productData.recommendations.map((rec, idx) => (
                    <div key={idx} className="bullet-item">
                      <span className="bullet-icon bullet-icon-check">✓</span>
                      <span>{rec}</span>
                    </div>
                  ))}
                  {productData.recommendations.length === 0 && (
                    <span className="empty-state">All risks mitigated. You are ready to launch!</span>
                  )}
                </div>
              </section>

              {/* Remaining vs Mitigated Risks Panel */}
              <section className="glass-card bullet-list-card" style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem'}}>
                <div>
                  <h3 className="panel-title" style={{fontSize: '0.95rem'}}>
                    <span style={{color: 'var(--color-danger)'}}>⚠</span> Remaining Risks
                  </h3>
                  <div style={{display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: '0.5rem'}}>
                    {productData.remaining_risks.map((risk, idx) => (
                      <div key={idx} className="bullet-item" style={{fontSize: '0.85rem'}}>
                        <span className="bullet-icon bullet-icon-cross">✗</span>
                        <span>{risk}</span>
                      </div>
                    ))}
                    {productData.remaining_risks.length === 0 && (
                      <span className="empty-state">No active risks remaining.</span>
                    )}
                  </div>
                </div>
                
                <div>
                  <h3 className="panel-title" style={{fontSize: '0.95rem'}}>
                    <span style={{color: 'var(--color-success)'}}>✓</span> Resolved / Mitigated
                  </h3>
                  <div style={{display: 'flex', flexDirection: 'column', gap: '0.5rem', marginTop: '0.5rem'}}>
                    {productData.resolved_risks.map((risk, idx) => (
                      <div key={idx} className="bullet-item" style={{fontSize: '0.85rem'}}>
                        <span className="bullet-icon bullet-icon-check">✓</span>
                        <span style={{color: 'var(--text-medium)', textDecoration: 'line-through'}}>{risk}</span>
                      </div>
                    ))}
                    {productData.resolved_risks.length === 0 && (
                      <span className="empty-state">No mitigated risks yet. Post solutions in the Band Room.</span>
                    )}
                  </div>
                </div>
              </section>

            </div>

          </div>
        )}

      </main>
    </div>
  )
}

export default App
