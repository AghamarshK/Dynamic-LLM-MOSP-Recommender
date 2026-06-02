from llm_service import generate_curriculum

def get_default_computer_science():
    """
    Fallback dynamic data inside data.py to ensure the program never crashes
    """
    return {
        "nodes": [
            "Programming Basics", "Data Structures", "Algorithms", 
            "Graph Theory", "Advanced Optimization"
        ],
        "edges": [
            ("Programming Basics", "Data Structures", {'t': 4, 'k': 5, 'c': 3}),
            ("Programming Basics", "Algorithms", {'t': 5, 'k': 6, 'c': 4}),
            ("Data Structures", "Algorithms", {'t': 3, 'k': 7, 'c': 5}),
            ("Data Structures", "Graph Theory", {'t': 4, 'k': 6, 'c': 4}),
            ("Algorithms", "Graph Theory", {'t': 3, 'k': 5, 'c': 4}),
            ("Algorithms", "Advanced Optimization", {'t': 6, 'k': 8, 'c': 7}),
            ("Graph Theory", "Advanced Optimization", {'t': 5, 'k': 7, 'c': 6})
        ]
    }

def get_field_data_interactive():
    """
    Prompts the user for a field. Uses an LLM to dynamically generate the graph, 
    allows strict topic subsetting, and handles manual injection of custom topics + t/k/c weights.
    Returns: (field_name, nodes, edges)
    """
    print("\n" + "="*45)
    print("🧠 Dynamic LLM Curriculum Generator 🧠")
    print("="*45)
    
    field_name = input("\nEnter the field of study you'd like to explore\n(e.g., 'Quantum Physics', 'Law', or press Enter for default 'Computer Science'): ").strip()
    
    if not field_name:
        print("Using default field: Computer Science")
        data = get_default_computer_science()
        field_name = "Computer Science"
    else:
        # Ask LLM wrapper for graph data
        data = generate_curriculum(field_name)
        if not data:
            print(f"Failed to generate curriculum for {field_name}. Falling back to Computer Science.")
            data = get_default_computer_science()
            field_name = "Computer Science"
            
    # Quick sanity check on generated data structure
    if "nodes" not in data or "edges" not in data:
        print("Model returned an invalid JSON schema. Falling back to default.")
        data = get_default_computer_science()
        field_name = "Computer Science"
            
    print(f"\nHere are the generated topics for {field_name}:")
    for i, node in enumerate(data['nodes']):
        print(f"  {i+1}. {node}")
        
    print("\nDo you want to extract only specific topics from this list?")
    keep_input = input("Enter exactly the topic names you want to keep (comma-separated),\nor simply press Enter to KEEP ALL topics: ").strip()
    
    if keep_input:
        keep_list = [t.strip().lower() for t in keep_input.split(',')]
        
        # Filter nodes strictly
        new_nodes = []
        for n in data['nodes']:
            if n.lower() in keep_list:
                new_nodes.append(n)
                
        # Filter edges (only keep edges where both U and V survived the filter)
        new_edges = []
        for u, v, w in data['edges']:
            u_match = next((n for n in new_nodes if n.lower() == u.lower()), None)
            v_match = next((n for n in new_nodes if n.lower() == v.lower()), None)
            
            if u_match and v_match:
                new_edges.append((u_match, v_match, w))
                
        data['nodes'] = new_nodes
        data['edges'] = new_edges
        print(f"Graph filtered down strictly to {len(data['nodes'])} topics.")
        
    # Manual Additions Input Loop
    while True:
        add_more = input("\nDo you want to manually add a custom topic missing from the graph? (y/n): ").strip().lower()
        if add_more != 'y':
            break
            
        topic_name = input("Enter the new custom topic name: ").strip()
        if not topic_name:
            continue
            
        if topic_name not in data['nodes']:
            data['nodes'].append(topic_name)
            
        print(f"\nAvailable topics to connect '{topic_name}' FROM:")
        for n in data['nodes']:
            print(f" - {n}")
            
        prereq = input("Enter a prerequisite topic name (or press Enter if none): ").strip()
        
        if prereq:
            # Safely match prerequisite node regardless of casing
            prereq_match = next((n for n in data['nodes'] if n.lower() == prereq.lower()), None)
            if prereq_match:
                try:
                    t = int(input("Estimated time to learn (hours) [e.g. 5]: ").strip())
                    k = int(input("Knowledge gain score (1-10) [e.g. 7]: ").strip())
                    c = int(input("Cognitive load score (1-10) [e.g. 5]: ").strip())
                    data['edges'].append((prereq_match, topic_name, {'t': t, 'k': k, 'c': c}))
                    print(f"Successfully added '{topic_name}' connected strictly from '{prereq_match}'.")
                except ValueError:
                    print("Invalid numbers entered. Topic created but edge skipped.")
            else:
                print(f"Prerequisite '{prereq}' not found in the graph. Edge skipped.")
                
        # Now logically ask if it should connect OUTWARD to a subsequent node
        successor = input(f"\nEnter a successor topic name that '{topic_name}' leads TO (or press Enter if none): ").strip()
        if successor:
            succ_match = next((n for n in data['nodes'] if n.lower() == successor.lower()), None)
            if succ_match:
                try:
                    t = int(input("Estimated time to learn (hours) [e.g. 5]: ").strip())
                    k = int(input("Knowledge gain score (1-10) [e.g. 7]: ").strip())
                    c = int(input("Cognitive load score (1-10) [e.g. 5]: ").strip())
                    data['edges'].append((topic_name, succ_match, {'t': t, 'k': k, 'c': c}))
                    print(f"Successfully connected '{topic_name}' to logically precede '{succ_match}'.")
                except ValueError:
                    print("Invalid numbers entered. Edge skipped.")
            else:
                print(f"Successor '{successor}' not found in the graph. Edge skipped.")
                
    return field_name, data['nodes'], data['edges']
