def evaluate(comb):
    num_templates = len(comb)
    unique_templates = len(set(i for cap, i, f in comb))
    total_slots = sum(cap for cap, i, f in comb)
    reuse_count = num_templates - unique_templates
    return (reuse_count, num_templates, total_slots)

print(evaluate([(5, 1, 'a'), (5, 1, 'a')]))
print(evaluate([(4, 1, 'a'), (5, 2, 'b'), (1, 3, 'c')]))
