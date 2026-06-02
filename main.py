from data import get_field_data_interactive
from graph import build_graph, find_all_paths, score_paths
from pareto import get_pareto_optimal_paths
from user_profile import get_learner_profile, apply_student_constraints
from display import display_recommendations
import time

def generate_experimental_report(chosen_field, start_course, end_course, 
                                 raw_paths, scored_paths, pareto_paths, final_paths, execution_time):

    print("\n\n===== EXPERIMENTAL DESIGN =====")
    print("System: Multi-Objective Optimization using Pareto Analysis")
    print(f"Domain: {chosen_field}")
    
    print("\nWorkflow:")
    print("1. Data Collection (LLM / Dataset)")
    print("2. Graph Construction")
    print("3. Path Generation")
    print("4. Path Scoring (Multi-objective)")
    print("5. Pareto Optimization")
    print("6. Constraint Filtering")
    print("7. Final Recommendation")

    print("\n===== EVALUATION =====")
    print(f"Start Course: {start_course}")
    print(f"End Course: {end_course}")
    print(f"Total Paths Generated: {len(raw_paths)}")
    print(f"Scored Paths: {len(scored_paths)}")
    print(f"Pareto Optimal Paths: {len(pareto_paths)}")
    print(f"Final Recommended Paths: {len(final_paths)}")
    print(f"Execution Time: {execution_time:.4f} seconds")

    # Optional simple quality indicator
    if len(pareto_paths) > 0:
        print("Optimization Status: SUCCESS (Non-dominated solutions found)")
    else:
        print("Optimization Status: FAILED")

def main():
    """
    Main entry point orchestrating the dynamically LLM-driven MOSP Recommender System.
    """
    print("\n--- Welcome to the Dynamic LLM MOSP Recommender System ---")
    start_time = time.time()
    
    # 1. Fetch dynamic data using LLM or fallback default
    chosen_field, nodes, edges = get_field_data_interactive()
    
    if not nodes:
        print("\nNo topics defined. Exiting.")
        return

    print(f"\nAvailable courses finalized for {chosen_field}:")
    for n in nodes:
        print(f"  - {n}")
        
    # Dynamic Start and End points with case-insensitive handling
    start_course_raw = input(f"\nEnter start course [Default: {nodes[0]}]: ").strip()
    start_course = nodes[0]
    for n in nodes:
        if start_course_raw.lower() == n.lower():
            start_course = n
            break

    end_course_raw = input(f"Enter end course [Default: {nodes[-1]}]: ").strip()
    end_course = nodes[-1]
    for n in nodes:
        if end_course_raw.lower() == n.lower():
            end_course = n
            break
        
    print(f"\nWe will calculate valid paths strictly from '{start_course}' to '{end_course}'.")
        
    # 2. Structure data inside directed network graph
    course_graph = build_graph(nodes, edges)
    
    # 3. Retrieve Learner Profile (Constraints and Mandatory Topics)
    student_profile = get_learner_profile()
    
    # 4. Generate candidate paths computationally mapping connections
    raw_paths = find_all_paths(course_graph, start_course, end_course, student_profile['required_topics'])
    
    if not raw_paths:
        print(f"\nNo possible mathematical paths found from '{start_course}' to '{end_course}' using those specific topic connections. Program will exit.")
        return
    
    # 5. Measure combinations for weights
    scored_paths = score_paths(course_graph, raw_paths)
    
    # 6. Isolate the optimal mathematical non-dominated routes
    pareto_optimal_paths = get_pareto_optimal_paths(scored_paths)
    
    # 7. Constrain strictly boundary conditions
    final_recommended_paths = apply_student_constraints(pareto_optimal_paths, student_profile)
    
    # 8. Output findings textually
    display_recommendations(final_recommended_paths)
    end_time = time.time()

    generate_experimental_report(
        chosen_field,
        start_course,
        end_course,
        raw_paths,
        scored_paths,
        pareto_optimal_paths,
        final_recommended_paths,
        end_time - start_time
    )

if __name__ == "__main__":
    main()
