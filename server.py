from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Any

# Import our modular Python MOSP scripts
from llm_service import generate_curriculum
from graph import build_graph, find_all_paths, score_paths
from pareto import get_pareto_optimal_paths
from user_profile import apply_student_constraints

app = FastAPI(title="MOSP Curriculum API")

# Enable CORS for the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In dev, allow all origin fetches
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerateRequest(BaseModel):
    field_name: str

class CalculateRequest(BaseModel):
    nodes: List[str]
    edges: List[List[Any]] # [u, v, {t: 1, k: 2, c: 3}]
    start_course: str
    end_course: str
    max_time: float
    min_knowledge: float
    max_load: float
    required_topics: List[str]

@app.post("/api/generate")
def api_generate(req: GenerateRequest):
    """ Calls Gemini LLM to create dynamic field graph data. """
    data = generate_curriculum(req.field_name)
    if not data:
        raise HTTPException(status_code=500, detail="Failed to generate dynamic curriculum with LLM. Ensure API Key is correct.")
    return data

@app.post("/api/calculate")
def api_calculate(req: CalculateRequest):
    """ Orchestrates the MOSP graph routing and Pareto optimal calculation. """
    # Validate starting conditions
    if req.start_course not in req.nodes or req.end_course not in req.nodes:
        raise HTTPException(status_code=400, detail="Start or End course not found in nodes.")
        
    # Reconstruct edges tuples
    formatted_edges = [tuple(e) for e in req.edges]
    
    # 1. Build Graph
    course_graph = build_graph(req.nodes, formatted_edges)
    
    # 2. Strict Mathematical Routing DFS
    raw_paths = find_all_paths(course_graph, req.start_course, req.end_course, req.required_topics)
    if not raw_paths:
        return {
            "paths": [], 
            "diagnostic": f"No mathematical pathways exist traversing strictly from '{req.start_course}' to '{req.end_course}'. The graph may be disconnected or you disabled a critical bridge node!"
        }
        
    # 3. Score all generated partial pathways
    scored = score_paths(course_graph, raw_paths)
    
    # 4. Strict dominance extraction (Pareto non-dominated)
    pareto = get_pareto_optimal_paths(scored)
    
    # 5. Filter strictly on user time/brain limits
    profile = {
        'max_time': req.max_time,
        'min_knowledge': req.min_knowledge,
        'max_load': req.max_load,
        'required_topics': req.required_topics
    }
    final_paths = apply_student_constraints(pareto, profile)
    
    if not final_paths:
        best_t = min(p['t'] for p in pareto)
        best_k = max(p['k'] for p in pareto)
        return {
            "paths": [], 
            "diagnostic": f"{len(pareto)} optimal paths were found, but ALL were filtered out by your tight constraints. For example, the fastest possible route takes {best_t} hours. Try relaxing your sliders!"
        }
    
    return {"paths": final_paths}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
