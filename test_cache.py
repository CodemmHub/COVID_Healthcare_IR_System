from web_system import WebInformationRetrievalSystem

system = WebInformationRetrievalSystem()

query = "Does aspirin help prevent severe COVID?"

print("\nFIRST PATIENT SEARCH")
system.search(query, top_k=5, user_profile="patient")

print("\nSECOND PATIENT SEARCH")
system.search(query, top_k=5, user_profile="patient")

print("\nCLINICIAN SEARCH")
system.search(query, top_k=5, user_profile="clinician")

print("\nCACHE ENTRIES:")
print(len(system.search_engine.search_cache))

print("\nCLEARING CACHE")
system.search_engine.clear_cache()

print("Remaining cache entries:")
print(len(system.search_engine.search_cache))