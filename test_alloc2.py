def allocate_templates(frames, target_count):
    if not frames:
        return []

    valid_frames = []
    # Assign a unique index to each frame to use as an identifier
    for i, f in enumerate(frames):
        c = f.get('image_input_count')
        if c is not None:
            try:
                valid_frames.append((int(c), i, f))
            except ValueError:
                pass

    if not valid_frames:
        return [frames[0]]

    valid_frames.sort(key=lambda x: x[0], reverse=True)

    from collections import deque
    q = deque()
    q.append((0, []))
    best_combination = None
    visited = set()

    def evaluate(combo):
        # combo is a list of (cap, index, frame)
        total_slots = sum(c for c, i, f in combo)
        num_templates = len(combo)
        # Count unique templates
        unique_templates = len(set(i for c, i, f in combo))
        return (
            num_templates,           # 1. Minimize total number of templates
            -unique_templates,       # 2. Maximize number of unique templates (negative so lower is better)
            total_slots,             # 3. Minimize total slots (avoid excess empty slots)
            tuple(-c for c, i, f in sorted(combo, key=lambda x: x[0], reverse=True)) # 4. Prefer larger capacities
        )

    while q:
        curr_sum, curr_frames = q.popleft()

        if curr_sum >= target_count:
            if best_combination is None:
                best_combination = curr_frames
            else:
                curr_score = evaluate(curr_frames)
                best_score = evaluate(best_combination)
                if curr_score < best_score:
                    best_combination = curr_frames
            continue

        if len(curr_frames) >= 10:
            continue

        for cap, i, frame in valid_frames:
            next_sum = curr_sum + cap
            next_frames = list(curr_frames)
            next_frames.append((cap, i, frame))
            
            # State identifier is the sorted tuple of frame indices
            state = tuple(sorted([idx for c, idx, f in next_frames]))
            if state not in visited:
                visited.add(state)
                q.append((next_sum, next_frames))

    if best_combination:
        return [f for cap, i, f in best_combination]

    largest = valid_frames[0]
    num_needed = (target_count + largest[0] - 1) // largest[0]
    return [largest[2]] * max(1, num_needed)

# --- Test logic ---
if __name__ == "__main__":
    frames = [
        {"image_input_count": 4, "name": "4-slot-A"},
        {"image_input_count": 4, "name": "4-slot-B"},
        {"image_input_count": 2, "name": "2-slot-A"},
    ]
    res = allocate_templates(frames, 10)
    print("10 images ->", [f['name'] for f in res])

    frames2 = [
        {"image_input_count": 4, "name": "4-slot-A"},
    ]
    res2 = allocate_templates(frames2, 8)
    print("8 images ->", [f['name'] for f in res2])

    frames3 = [
        {"image_input_count": 3, "name": "3-slot-A"},
        {"image_input_count": 3, "name": "3-slot-B"},
        {"image_input_count": 3, "name": "3-slot-C"},
    ]
    res3 = allocate_templates(frames3, 9)
    print("9 images ->", [f['name'] for f in res3])
