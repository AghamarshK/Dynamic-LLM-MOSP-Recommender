import networkx as nx

def build_graph(nodes, edges):
    """
    Creates a NetworkX directed graph from the lists of nodes and edges.
    """
    graph = nx.DiGraph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from(edges)
    return graph

def find_all_paths(graph, start_course, end_course, required_topics=None):
    """
    Finds Pareto-optimal simple paths from start to end course actively during traversal.
    Uses a Label-Setting Algorithm (Pareto Pruning during DFS) to prevent exponential blowout.
    """
    if start_course not in graph.nodes or end_course not in graph.nodes:
        return []
        
    # Standardize required topics to exact case matches for state tracking
    req_topics = set()
    if required_topics:
        required_topics_lower = [t.lower() for t in required_topics]
        for node in graph.nodes:
            if node.lower() in required_topics_lower:
                req_topics.add(node)
                
    # memo[node] stores states: a list of (t, k, c, visited_req_topics_frozenset)
    memo = {node: [] for node in graph.nodes}
    valid_paths = []
    
    # Stack stores: (current_node, current_path_list, cum_t, cum_k, cum_c, visited_reqs_set)
    initial_reqs = frozenset([start_course]) if start_course in req_topics else frozenset()
    stack = [(start_course, [start_course], 0, 0, 0, initial_reqs)]
    
    while stack:
        curr, path, t, k, c, reqs = stack.pop()
        
        # 1. Pareto Pruning Check at `curr` node
        is_dominated = False
        surviving_states = []
        
        for state_t, state_k, state_c, state_reqs in memo[curr]:
            # If an existing path to this node dominates our current path, stop exploring
            time_be = state_t <= t
            know_be = state_k >= k
            load_be = state_c <= c
            reqs_be = state_reqs.issuperset(reqs) # Subpath must hold equal or more mandatory topics
            
            if time_be and know_be and load_be and reqs_be:
                # Is it strictly better or exactly identical? Prune to avoid duplicate exponential runs
                if (state_t < t) or (state_k > k) or (state_c < c) or (len(state_reqs) > len(reqs)):
                    is_dominated = True
                    break
                elif state_t == t and state_k == k and state_c == c and len(state_reqs) == len(reqs):
                    is_dominated = True
                    break
        
        if is_dominated:
            continue # Prune this branch immediately
            
        # We survived pruning! Clean up old worse states to keep memoization small
        for state_t, state_k, state_c, state_reqs in memo[curr]:
            curr_time_be = t <= state_t
            curr_know_be = k >= state_k
            curr_load_be = c <= state_c
            curr_reqs_be = reqs.issuperset(state_reqs)
            
            # If we dominate the older state, discard it. Otherwise, keep it.
            if curr_time_be and curr_know_be and curr_load_be and curr_reqs_be and \
               ((t < state_t) or (k > state_k) or (c < state_c) or (len(reqs) > len(state_reqs))):
                pass
            else:
                surviving_states.append((state_t, state_k, state_c, state_reqs))
                
        surviving_states.append((t, k, c, reqs))
        memo[curr] = surviving_states
        
        # 2. Check if reached destination
        if curr == end_course:
            if len(reqs) == len(req_topics):
                valid_paths.append(path)
            continue
            
        # 3. Explore successors
        for neighbor in graph.successors(curr):
            if neighbor not in path: # Enforce simple paths (no cycles)
                edge_data = graph[curr][neighbor]
                new_t = t + edge_data.get('t', 0)
                new_k = k + edge_data.get('k', 0)
                new_c = c + edge_data.get('c', 0)
                
                new_reqs = reqs.union([neighbor]) if neighbor in req_topics else reqs
                stack.append((neighbor, path + [neighbor], new_t, new_k, new_c, new_reqs))
                
    return valid_paths

def score_paths(graph, paths):
    """
    Calculates the total time (t), knowledge (k), and cognitive load (c)
    for each path systematically.
    """
    scored_paths = []
    
    for path in paths:
        total_time = 0
        total_knowledge = 0
        total_cognitive_load = 0
        
        for i in range(len(path) - 1):
            course_u = path[i]
            course_v = path[i+1]
            edge_data = graph[course_u][course_v]
            
            total_time += edge_data['t']
            total_knowledge += edge_data['k']
            total_cognitive_load += edge_data['c']
            
        scored_paths.append({
            'path': path,
            't': total_time,
            'k': total_knowledge,
            'c': total_cognitive_load
        })
        
    return scored_paths
