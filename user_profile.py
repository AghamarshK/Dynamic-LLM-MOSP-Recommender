def get_learner_profile():
    """
    Asks the student for their personal time limits and minimum knowledge expectations.
    Uses categorical values for Cognitive Load and converts them to integers.
    """
    print("\n" + "="*45)
    print("🎓 Dynamic MOSP Learning Path Recommender 🎓")
    print("="*45)
    
    try:
        max_time_input = input("1. Maximum study time available (hours) [e.g. 25]: ")
        max_time_val = float(max_time_input) if max_time_input.strip() else 999
        
        min_know_input = input("2. Minimum knowledge gain you want (score) [e.g. 10]: ")
        min_know_val = float(min_know_input) if min_know_input.strip() else 0
        
    except ValueError:
        print("Invalid number entered. Using default relaxed numeric constraints.")
        max_time_val, min_know_val = 999, 0
        
    load_input = input("3. Maximum cognitive load you can tolerate (Low/Medium/High): ").strip().lower()
    
    if load_input == "low":
        max_load_val = 12
    elif load_input == "medium":
        max_load_val = 22
    elif load_input == "high":
        max_load_val = 999
    else:
        print("Unrecognized category. Setting cognitive load tolerance to 'High'.")
        max_load_val = 999
        
    required_topics_input = input("\n4. Any specific topic names you MUST study?\n(Enter comma-separated, or press Enter to skip): ")
    required_topics_list = [t.strip() for t in required_topics_input.split(',')] if required_topics_input.strip() else []
    
    return {
        'max_time': max_time_val,
        'min_knowledge': min_know_val,
        'max_load': max_load_val,
        'required_topics': required_topics_list
    }

def apply_student_constraints(paths, profile):
    """
    Filters the Pareto-optimal paths down to only those that meet the student's constraints.
    """
    valid_paths = []
    
    for path in paths:
        if (path['t'] <= profile['max_time'] and 
            path['k'] >= profile['min_knowledge'] and 
            path['c'] <= profile['max_load']):
            valid_paths.append(path)
            
    return valid_paths
