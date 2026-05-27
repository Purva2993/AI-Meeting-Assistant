from src.summarization import summarize
from src.email_sender import send_follow_up_email

transcript = """
Hello everyone, welcome to the Q4 planning meeting.
John will lead the backend API integration by December 15th.
Sarah will handle the frontend dashboard design and present a prototype next week.
The team agreed to increase testing coverage to 80 percent before the release.
"""

result = summarize(transcript)

print("Sending email to:", "your_gmail@gmail.com")
print("Attendees found:", result['attendees'])
print()

send_follow_up_email(
    to_emails=["your_gmail@gmail.com"],
    meeting_title="Q4 Planning Meeting",
    summary_result=result
)