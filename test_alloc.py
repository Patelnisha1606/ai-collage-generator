def allocate_templates(frames, target_count):
    if not frames:
        return []

    # Filter out frames without valid image_input_count
    valid_frames = []
    for f in frames:
        c = f.get('image_input_count')
        if c is not None:
            try:
                valid_frames.append((int(c), f))
            except ValueError:
                pass
                
    if not valid_frames:
        return [frames[0]] # fallback
        
    valid_frames.sort(key=lambda x: x[0], reverse=True)
    
    # Simple BFS to find the best combination
    from collections import deque
    
    # queue stores: (current_sum, list_of_frames)
    q = deque()
    q.append((0, []))
    
    best_combination = None
    
    # We want to minimize len(S), then minimize sum(S) - N
    # since BFS processes length level by level, the first valid one we find will have minimum len(S)
    
    visited = set()
    
    while q:
        curr_sum, curr_frames = q.popleft()
        
        if curr_sum >= target_count:
            if best_combination is None:
                best_combination = curr_frames
            else:
                # Compare with best
                best_sum = sum(c for c, _ in best_combination)
                if curr_sum < best_sum:
                    best_combination = curr_frames
                elif curr_sum == best_sum:
                    # Prefer larger individual templates
                    # by checking the first different capacity
                    for (c1, _), (c2, _) in zip(curr_frames, best_combination):
                        if c1 > c2:
                            best_combination = curr_frames
                            break
                        elif c1 < c2:
                            break
            # Continue checking this level for better sums, but don't expand further
            continue
            
        # We only want to search up to an arbitrary depth limit (e.g. 10 templates)
        if len(curr_frames) >= 10:
            continue
            
        for cap, frame in valid_frames:
            # Create a state tuple to avoid redundant searches
            # Sort the capacities to treat combinations like (4,3) and (3,4) as the same state
            next_sum = curr_sum + cap
            next_frames = list(curr_frames)
            next_frames.append((cap, frame))
            
            # State identifier
            state = tuple(sorted([c for c, _ in next_frames]))
            if state not in visited:
                visited.add(state)
                q.append((next_sum, next_frames))
                
    if best_combination:
        return [f for cap, f in best_combination]
    
    # Fallback to just returning the largest template repeatedly if BFS fails
    largest = valid_frames[0]
    num_needed = (target_count + largest[0] - 1) // largest[0]
    return [largest[1]] * num_needed

# Test
frames = [
    {"image_input_count": 4, "name": "4-slot"},
    {"image_input_count": 3, "name": "3-slot"},
]

print("7 images:", [f['name'] for f in allocate_templates(frames, 7)])

frames2 = [
    {"image_input_count": 2, "name": "2-slot"},
    {"image_input_count": 4, "name": "4-slot"},
    {"image_input_count": 6, "name": "6-slot"},
]
print("10 images:", [f['name'] for f in allocate_templates(frames2, 10)])

frames3 = [
    {"image_input_count": 5, "name": "5-slot"},
    {"image_input_count": 4, "name": "4-slot"},
]
print("13 images:", [f['name'] for f in allocate_templates(frames3, 13)])
print("1 image:", [f['name'] for f in allocate_templates(frames2, 1)])
