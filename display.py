def display_recommendations(recommended_paths):
    """
    Prints the final recommended paths in a clear formatting.
    """
    print("\n--- Recommended Learning Paths ---")
    if len(recommended_paths) == 0:
        print("No paths match your constraints. Please relax your time, knowledge, or cognitive load requirements.")
    else:
        for index in range(len(recommended_paths)):
            path_dict = recommended_paths[index]
            path_str = " → ".join(path_dict['path'])
            print(f"Path {index + 1}: {path_str}")
            print(f"         Time: {path_dict['t']}h | Knowledge: {path_dict['k']} | Cognitive Load: {path_dict['c']}")
