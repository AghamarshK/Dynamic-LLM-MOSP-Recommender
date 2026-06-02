def dominates(path1, path2):
    """
    Checks if path1 mathematically dominates path2 based on Pareto optimality.
    path1 dominates path2 if:
    - It has lower or equal time, higher or equal knowledge, lower or equal load
    - AND it is strictly better in at least one objective.
    """
    time_is_better_or_equal = path1['t'] <= path2['t']
    knowledge_is_better_or_equal = path1['k'] >= path2['k']
    load_is_better_or_equal = path1['c'] <= path2['c']
    
    time_is_strictly_better = path1['t'] < path2['t']
    knowledge_is_strictly_better = path1['k'] > path2['k']
    load_is_strictly_better = path1['c'] < path2['c']
    
    is_better_or_equal_overall = time_is_better_or_equal and knowledge_is_better_or_equal and load_is_better_or_equal
    is_strictly_better_somewhere = time_is_strictly_better or knowledge_is_strictly_better or load_is_strictly_better
    
    return is_better_or_equal_overall and is_strictly_better_somewhere

def get_pareto_optimal_paths(scored_paths):
    """
    Compares all paths against each other and removes those that are dominated.
    Returns the final list of Pareto-optimal paths.
    """
    pareto_paths = []
    
    for i in range(len(scored_paths)):
        current_path = scored_paths[i]
        is_dominated = False
        
        for j in range(len(scored_paths)):
            if i == j:
                continue
            other_path = scored_paths[j]
            
            if dominates(other_path, current_path):
                is_dominated = True
                break
                
        if not is_dominated:
            pareto_paths.append(current_path)
            
    return pareto_paths
