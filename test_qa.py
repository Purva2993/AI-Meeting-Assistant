from src.rag import answer_question

questions = [
      "Who is handling the backend API integration?",
      "What is Sarah's task?",
      "What is the testing coverage target?",
      "When is John's deadline?"
  ]

for q in questions:
      result = answer_question(q)
      print(f"Q: {q}")
      print(f"A: {result['answer']}")
      print(f"Sources: {result['sources']}")
      print()
