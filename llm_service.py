import json
import urllib.request
import urllib.error
import os

# Load API key from environment variable
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyAG19TaCzWrXT7GtvvE5CnK3s-wbWm8ry4")

def generate_curriculum(field_name):
    """
    Calls the Gemini REST API to dynamically generate a curriculum graph.
    Returns a dictionary with 'nodes' and 'edges'.
    """
    if GEMINI_API_KEY == "YOUR_API_KEY_HERE" or not GEMINI_API_KEY:
        print("ERROR: Please insert your Gemini API key inside llm_service.py")
        return None
        
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    
    prompt = f"""
    You are an expert curriculum designer. The user wants to study the field: {field_name}.
    Generate a list of 10 to 15 key topics/subtopics in this field that form a natural learning progression from basics to advanced.
    Then, generate prerequisite relationships (edges) between them to form a directed graph.
    For each edge, assign three weights as integers:
    - t: estimated time to learn in hours (e.g., 2 to 20)
    - k: knowledge gain score out of 10 (e.g., 5 to 10)
    - c: cognitive load / stress score out of 10 (e.g., 3 to 10)

    Respond ONLY with raw strictly valid JSON in exactly this structure (no markdown fences, just the exact JSON object):
    {{
      "nodes": ["Topic 1", "Topic 2", "Topic 3"],
      "edges": [
        ["Topic 1", "Topic 2", {{"t": 4, "k": 5, "c": 3}}],
        ["Topic 2", "Topic 3", {{"t": 6, "k": 7, "c": 5}}]
      ]
    }}
    """
    
    data = {
        "contents": [{"parts":[{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2
        }
    }
    
    req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers={"Content-Type": "application/json"})
    
    print(f"\nGenerative AI is crafting a custom curriculum for '{field_name}'... (this may take a few seconds)")
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode("utf-8"))
            text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
            
            # Subtly strip markdown styling if model wraps the output despite instructions
            if text.startswith("```json"):
                text = text[7:]
            if text.startswith("```"):
                text = text[3:]
            if text.endswith("```"):
                text = text[:-3]
                
            graph_data = json.loads(text.strip())
            return graph_data
            
    except urllib.error.HTTPError as e:
        print(f"API Error: HTTP {e.code} - {e.reason}")
        print("Detailed Error:", e.read().decode())
        return None
    except json.JSONDecodeError:
        print("API Error: Received output but it was not valid JSON.")
        return None
    except Exception as e:
        print(f"Unexpected API error: {e}")
        return None
