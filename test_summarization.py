from src.summarization import summarize

transcript = """
  Hello everyone, welcome to the Q4 planning meeting.
  John will lead the backend API integration by December 15th.
  Sarah will handle the frontend dashboard design and present a prototype next week.
  The team agreed to increase testing coverage to 80 percent before the release.
  """

result = summarize(transcript)
print("SUMMARY:")
print(result['summary'])
print()
print("AGENDA:")
for item in result['agenda']:
    print("-", item)
print()
print("ATTENDEES:")
for name in result['attendees']:
    print("-", name)
print()
print("ACTION ITEMS:")
for item in result['action_items']:
    print("-", item)
#print('RAW LLM OUTPUT:')
#print(result['raw'])