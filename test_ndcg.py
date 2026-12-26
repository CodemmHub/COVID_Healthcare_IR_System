from ndcg import calculate_ndcg


# Example graded relevance judgements, in the order the system ranked them
relevance_scores = [3, 2, 0, 1, 0]

# calculate_ndcg needs the ideal (best possible) ordering as its third argument.
# Here the ideal list is the same grades sorted from highest to lowest.
ideal_relevance_scores = sorted(relevance_scores, reverse=True)

# Calculate NDCG@5
score = calculate_ndcg(relevance_scores, 5, ideal_relevance_scores)

print("NDCG@5:", round(score, 4))
print("NDCG percentage:", round(score * 100, 2), "%")

# A perfect ranking must score exactly 1.0, a quick sanity check
assert calculate_ndcg(ideal_relevance_scores, 5, ideal_relevance_scores) == 1.0
