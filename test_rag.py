from src.rag import store_meeting, query_meetings
 # Store a meeting
store_meeting(
     meeting_id="meeting_001",
     transcript="""
     Hello everyone, welcome to the Q4 planning meeting. 
     John will lead the backend API integration by December 15th. 
     Sarah will handle the frontend dashboard design and present a prototype next week. 
     The team agreed to increase testing coverage to 80 percent before the release.
     """,
     metadata={"title": "Q4 Planning", "date": "2024-11-01"}
 )
 # Query it
results = query_meetings("Who is responsible for the backend?")
print("Query: Who is responsible for the backend?")
print()
for r in results:
     print(f"Meeting: {r['meeting_id']}")
     print(f"Text: {r['text']}")
     print(f"Relevance score: {round(r['distance'], 4)}")
     print()