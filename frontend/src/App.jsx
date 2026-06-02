import { useState } from 'react';
import './index.css';

function App() {
  const [step, setStep] = useState(1);
  const [field, setField] = useState('Computer Science');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  // Graph state
  const [graphData, setGraphData] = useState({ nodes: [], edges: [] });
  // Selected topics from the graph
  const [selectedTopics, setSelectedTopics] = useState(new Set());
  
  // Custom Topic Add
  const [customName, setCustomName] = useState('');
  const [customPrereq, setCustomPrereq] = useState('');
  const [ct, setCt] = useState(5);
  const [ck, setCk] = useState(5);
  const [cc, setCc] = useState(5);

  // Constraints
  const [startCourse, setStartCourse] = useState('');
  const [endCourse, setEndCourse] = useState('');
  const [maxTime, setMaxTime] = useState(50);
  const [minKnow, setMinKnow] = useState(0);
  const [maxLoadCategory, setMaxLoadCategory] = useState("high");
  
  // Results
  const [paths, setPaths] = useState([]);
  const [diagnosticMsg, setDiagnosticMsg] = useState(null);

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('http://localhost:8000/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ field_name: field || 'Computer Science' })
      });
      if (!res.ok) throw new Error("Failed to generate curriculum. Check API key in llm_service.py.");
      const data = await res.json();
      setGraphData(data);
      setSelectedTopics(new Set(data.nodes)); // Select all by default
      if (data.nodes.length > 0) {
        setStartCourse(data.nodes[0]);
        setEndCourse(data.nodes[data.nodes.length - 1]);
      }
      setStep(2);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const toggleTopic = (node) => {
    const next = new Set(selectedTopics);
    if (next.has(node)) next.delete(node);
    else next.add(node);
    setSelectedTopics(next);
  };

  const handleAddCustom = () => {
    if (!customName) return;
    const newNodes = [...graphData.nodes, customName];
    let newEdges = [...graphData.edges];
    if (customPrereq && selectedTopics.has(customPrereq)) {
      newEdges.push([customPrereq, customName, { t: ct, k: ck, c: cc }]);
    }
    setGraphData({ nodes: newNodes, edges: newEdges });
    setSelectedTopics(prev => new Set(prev).add(customName));
    setCustomName('');
    setCustomPrereq('');
  };

  const handleCalculate = async () => {
    setLoading(true);
    setError(null);
    try {
      // Get the required numeric load limit mapped dynamically
      let maxLoadNumeric = 999;
      if (maxLoadCategory === "low") maxLoadNumeric = 12;
      else if (maxLoadCategory === "medium") maxLoadNumeric = 22;

      // Filter graph to only keep selected nodes
      const filteredNodes = Array.from(selectedTopics);
      const filteredEdges = graphData.edges.filter(e => 
        selectedTopics.has(e[0]) && selectedTopics.has(e[1])
      );

      const payload = {
        nodes: filteredNodes,
        edges: filteredEdges,
        start_course: startCourse,
        end_course: endCourse,
        max_time: maxTime,
        min_knowledge: minKnow,
        max_load: maxLoadNumeric,
        required_topics: []
      };

      const res = await fetch('http://localhost:8000/api/calculate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error("Calculation failed");
      const data = await res.json();
      
      if (data.diagnostic) {
        setDiagnosticMsg(data.diagnostic);
      } else {
        setDiagnosticMsg(null);
      }
      
      setPaths(data.paths);
      setStep(4);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="hero">
        <h1>Dynamic <span>Learning</span> Paths</h1>
        <p>Curated AI curriculums optimized by MOSP</p>
      </header>

      <main className="content">
        {error && <div className="glass-card error-card fade-in" style={{marginBottom: '2rem'}}>{error}</div>}

        {step === 1 && (
          <div className="glass-card fade-in">
            <h2>What do you want to learn?</h2>
            <input 
              type="text" 
              value={field} 
              onChange={e => setField(e.target.value)} 
              placeholder="e.g. Quantum Physics, Web Engineering"
            />
            <button className="primary-btn mt-2" onClick={handleGenerate} disabled={loading}>
              {loading ? <span className="spinner"></span> : "Generate Paradigm →"}
            </button>
          </div>
        )}

        {step === 2 && (
          <div className="glass-card wide fade-in">
            <h2>Customize your curriculum</h2>
            <p className="subtitle">Select the exact topics you want the engine to consider navigating through.</p>
            
            <div className="chips-container">
              {graphData.nodes.map(n => (
                <button 
                  key={n} 
                  className={`chip ${selectedTopics.has(n) ? 'active' : ''}`}
                  onClick={() => toggleTopic(n)}
                >
                  {n}
                </button>
              ))}
            </div>

            <div className="custom-topic-box">
              <h3>Inject Custom Topic</h3>
              <div className="flex-row">
                <input type="text" placeholder="Topic Name" value={customName} onChange={e=>setCustomName(e.target.value)} />
                <select value={customPrereq} onChange={e=>setCustomPrereq(e.target.value)}>
                  <option value="">No Prerequisite (Roots Node)</option>
                  {Array.from(selectedTopics).map(n => <option key={n} value={n}>{n}</option>)}
                </select>
                <div className="mini-inputs">
                  <input type="number" title="Time (hrs)" placeholder="t" value={ct} onChange={e=>setCt(Number(e.target.value))} />
                  <input type="number" title="Knowledge" placeholder="k" value={ck} onChange={e=>setCk(Number(e.target.value))} />
                  <input type="number" title="Stress" placeholder="c" value={cc} onChange={e=>setCc(Number(e.target.value))} />
                </div>
                <button className="secondary-btn" onClick={handleAddCustom}>+ Add</button>
              </div>
            </div>

            <button className="primary-btn mt-2" onClick={() => setStep(3)}>Set Constraints & Route →</button>
          </div>
        )}

        {step === 3 && (
          <div className="glass-card fade-in">
            <h2>Set Target Parameters</h2>
            
            <div className="form-group">
              <label>Starting Concept</label>
              <select value={startCourse} onChange={e=>setStartCourse(e.target.value)}>
                {Array.from(selectedTopics).map(n => <option key={n} value={n}>{n}</option>)}
              </select>
            </div>

            <div className="form-group">
              <label>Ultimate Goal (End Concept)</label>
              <select value={endCourse} onChange={e=>setEndCourse(e.target.value)}>
                {Array.from(selectedTopics).map(n => <option key={n} value={n}>{n}</option>)}
              </select>
            </div>

            <div className="form-group slide-group">
              <label>
                Max Allowed Study Time: <strong>{maxTime} hours</strong>
                <span style={{display: 'block', fontSize: '0.8rem', opacity: 0.7, marginTop: '2px'}}>
                  (Reference: Total sum of all available topics is ~{graphData.edges.reduce((sum, e) => sum + e[2].t, 0)} hrs)
                </span>
              </label>
              <input type="range" min="1" max={Math.max(250, graphData.edges.reduce((sum, e) => sum + e[2].t, 0))} value={maxTime} onChange={e=>setMaxTime(Number(e.target.value))} />
            </div>

            <div className="form-group slide-group">
              <label>
                Min Knowledge Needed: <strong>{minKnow} points</strong>
                <span style={{display: 'block', fontSize: '0.8rem', opacity: 0.7, marginTop: '2px'}}>
                  (Reference: Total sum of all available topics is ~{graphData.edges.reduce((sum, e) => sum + e[2].k, 0)} pts)
                </span>
              </label>
              <input type="range" min="0" max={Math.max(150, graphData.edges.reduce((sum, e) => sum + e[2].k, 0))} value={minKnow} onChange={e=>setMinKnow(Number(e.target.value))} />
            </div>

            <div className="form-group">
              <label>Cognitive Load Tolerance (Stress)</label>
              <select value={maxLoadCategory} onChange={e=>setMaxLoadCategory(e.target.value)}>
                <option value="low">Low (Chill Mode)</option>
                <option value="medium">Medium (Standard)</option>
                <option value="high">High (Intensive Bootcamp)</option>
              </select>
            </div>

            <button className="primary-btn mt-2" onClick={handleCalculate} disabled={loading}>
              {loading ? <span className="spinner"></span> : "Calculate Pareto Matrix →"}
            </button>
          </div>
        )}

        {step === 4 && (
          <div className="results-container fade-in">
            <div className="title-row">
              <h2>Optimal Pareto Paths 🏆</h2>
              <div style={{display: 'flex', gap: '0.8rem'}}>
                <button className="secondary-btn" onClick={() => setStep(3)}>← Adjust Parameters</button>
                <button className="secondary-btn" onClick={() => {
                  setStep(1);
                  setGraphData({nodes: [], edges: []});
                  setSelectedTopics(new Set());
                }}>Start Over (New Field)</button>
              </div>
            </div>
            
            {paths.length === 0 ? (
              <div className="glass-card error-card">
                {diagnosticMsg || "No mathematically possible routes found under these dense constraints. Try relaxing time or stress limits!"}
              </div>
            ) : (
              <div className="path-grid">
                {paths.map((p, i) => (
                  <div className="path-card" key={i}>
                    <div className="badge">Option {i + 1}</div>
                    <ul className="trail">
                      {p.path.map((node, j) => (
                        <li key={node}>
                          <span className="dot"></span>
                          {node}
                          {j !== p.path.length-1 && <div className="line"></div>}
                        </li>
                      ))}
                    </ul>
                    <div className="stats-row">
                      <div className="stat tooltip" title="Hours"><span>⌛</span> {p.t}h</div>
                      <div className="stat tooltip" title="Knowledge Gained"><span>🧠</span> {p.k}</div>
                      <div className="stat tooltip" title="Cognitive Fatigue"><span>💥</span> {p.c}</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
