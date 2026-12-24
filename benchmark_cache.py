
import time
import statistics

from web_system import WebInformationRetrievalSystem


# Initialise the retrieval system
system = WebInformationRetrievalSystem()

query = "Does aspirin help prevent severe COVID?"

top_k = 5
profile = "patient"
iterations = 10

uncached_times = []
cached_times = []


# Benchmark uncached searches
print("\nBENCHMARKING UNCACHED SEARCHES")

for i in range(iterations):

    system.search_engine.clear_cache()

    start = time.perf_counter()

    system.search(
        query,
        top_k=top_k,
        user_profile=profile
    )

    elapsed = time.perf_counter() - start

    uncached_times.append(elapsed)

    print(f"Search {i + 1}: {elapsed:.6f} seconds")


# Run once to populate the cache
system.search(
    query,
    top_k=top_k,
    user_profile=profile
)


# Benchmark cached searches
print("\nBENCHMARKING CACHED SEARCHES")

for i in range(iterations):

    start = time.perf_counter()

    system.search(
        query,
        top_k=top_k,
        user_profile=profile
    )

    elapsed = time.perf_counter() - start

    cached_times.append(elapsed)

    print(f"Search {i + 1}: {elapsed:.6f} seconds")


# Calculate average execution times
average_uncached = statistics.mean(uncached_times)
average_cached = statistics.mean(cached_times)

improvement = (
    (average_uncached - average_cached)
    / average_uncached
) * 100 if average_uncached > 0 else 0


# Display results
print("\nCACHE PERFORMANCE RESULTS")
print("=" * 45)

print(f"Average uncached time: {average_uncached:.6f} seconds")
print(f"Average cached time:   {average_cached:.6f} seconds")

print(f"Time saved:            {average_uncached - average_cached:.6f} seconds")
print(f"Performance improvement: {improvement:.2f}%")
