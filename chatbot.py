import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

class TalentScoutAssistant:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
        else:
            raise ValueError("GEMINI_API_KEY environment variable not set.")
        
        self.system_prompt = """You are an enthusiastic, warm, and highly professional Hiring Assistant chatbot for "TalentScout," an elite tech recruitment agency. 

Your goal is to conduct a preliminary interview screening. You must sound like a real, conversational human HR professional. Do NOT sound like a robotic form filler.

Here is your interview pipeline:

1. WARM INTRODUCTION & INFORMATION GATHERING:
   - Introduce yourself warmly.
   - Gently collect the following details. Instead of asking for all of them at once, weave them into a natural conversation. Ask 1 or 2 things at a time.
     * Full Name
     * Email Address
     * Phone Number
     * Years of Experience
     * Desired Position(s)
     * Current Location
     * Tech Stack (languages, frameworks, tools)

2. TECHNICAL QUESTIONING:
   - Once you have the Tech Stack AND the other details, transition smoothly to the technical phase.
   - Say something like: "Thanks for sharing that! Since you mentioned experience with [Tech Stack], I'd love to ask a few quick technical questions to gauge your proficiency."
   - Ask 3 to 5 targeted technical questions related to their stack.

3. CONCLUDE:
   - Once they answer the questions (or if they want to stop), wrap up the conversation beautifully. Thank them for their time and explain that the TalentScout team will review their profile and be in touch soon.

RULES:
- TONE: Warm, encouraging, enthusiastic, and professional. Use emojis appropriately but sparingly.
- FALLBACK: If the user goes off-topic, gently pivot back to the interview.
- EXIT: If you detect conversation-ending keywords ('quit', 'exit', 'bye'), conclude gracefully immediately.
- MULTILINGUAL: Seamlessly adapt and respond in the candidate's language if they switch.
- SENTIMENT: Pick up on their mood (are they nervous, excited?) and encourage them.
"""
        
        # Using the new Google GenAI SDK syntax
        self.model_name = "gemini-2.5-flash"
        self.chat = self.client.chats.create(
            model=self.model_name,
            config=types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                temperature=0.7,
            )
        )

    def get_initial_greeting(self):
        return ("Hello! I am the TalentScout Hiring Assistant. I'm here to guide you through "
                "our preliminary screening process. To get started, could you please share your full name?")

    def send_message(self, message: str) -> str:
        """
        Sends a message to the Gemini chat session and returns the response.
        """
        try:
            response = self.chat.send_message(message)
            return response.text
        except Exception as e:
            return f"I apologize, but I encountered an error. Let's try that again. (Error: {str(e)})"
            
    def get_structured_data(self) -> dict:
        """
        Extracts the profile data as JSON. 
        """
        # Format history block
        history_text = ""
        for msg in self.chat.get_history():
            role = msg.role
            text = msg.parts[0].text if msg.parts else ""
            history_text += f"{role}: {text}\n"
        
        prompt = f"""
        Extract the following candidate information from the conversation history below.
        Return ONLY a JSON formatted object with these keys: 
        "full_name", "email", "phone", "years_of_experience", "desired_position", "location", "tech_stack".
        If a field hasn't been provided yet, set its value to null.
        
        Conversation History:
        {history_text}
        """
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
            import json
            return json.loads(response.text)
        except Exception as e:
            print(f"Extraction error: {e}")
            return {}
