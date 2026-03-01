# TalentScout Hiring Assistant Chatbot

## Project Overview
The TalentScout Hiring Assistant is an intelligent chatbot designed to assist in the initial screening of candidates for tech placements. It leverages Streamlit for an intuitive UI and the powerful Gemini API (gemini-1.5-flash) to naturally gather candidate details (Name, Email, Phone, Years of Experience, Desired Position, Location) and dynamically generate technical questions based on the candidate's tech stack.

## Installation Instructions

### Prerequisites
- Python 3.8+
- [Git](https://git-scm.com/) installed (for version control)

### Setup

1. **Clone the repository:**
   ```bash
   # cd to your desired directory
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   # On Windows use:
   venv\Scripts\activate
   # On macOS/Linux use:
   # source venv/bin/activate
   ```

3. **Install the required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables:**
   A `.env` file should be present in the root directory with your Gemini API key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

## Usage Guide
To start the application, run the following command in your terminal:
```bash
streamlit run app.py
```
This will open the application in your default web browser (typically at http://localhost:8501).
Interact with the chatbot as if you were a candidate. It will ask for your details and proceed to ask technical questions once you provide a tech stack. To exit early, type "quit" or "exit".

## Technical Details & Architecture
- **Frontend Framework:** [Streamlit](https://streamlit.io/) provides a fast, minimal, and fully-featured python-based frontend. Custom CSS has been injected using `st.markdown` to ensure an "ultra-professional" UI matching modern tech agency aesthetics.
- **Backend Model:** The application utilizes [Google Generative AI (Gemini 2.5 Flash)](https://ai.google.dev/) to process conversational inputs. It is heavily system-prompted to handle context, flow, and gracefully navigate user diversions.
- **Data Persistence Strategy:** `database.py` handles writing extracted JSON structures to a local mock database (`candidates.json`). This showcases handling sensitive candidate information securely without requiring external database setups during evaluation.

## Prompt Design
The primary logic relies on crafting an effective system instruction (`chatbot.py`). The prompt defines the AI's persona, its exact pipeline (1. Information Gathering, 2. Technical Question Generation, 3. Conclusion), and core rules (fallback responses, exit words, and multilingual/sentiment awareness).

Additionally, structured extraction is utilized out-of-band: The chat history is packaged into an isolated prompt that asks a new instance of the model to output *only JSON* mapping keys like "full_name", "email", etc., effectively creating structured data out of unstructured conversations. 

## Challenges & Solutions
1. **Handling Context & Unexpected Inputs:**
   - **Challenge:** LLMs can easily be distracted by edge-case prompts (e.g. "Tell me a joke" instead of answering the screening). 
   - **Solution:** Emphasized a "Fallback Rule" in the system instructions ensuring the assistant acknowledges but firmly steers the candidate back to the missing required information parameters.
   
2. **Reliable JSON Parsing:**
   - **Challenge:** LLMs often output leading/trailing markdown (e.g., ` ```json ... ``` `) that breaks standard `json.loads`.
   - **Solution:** Applied programmatic stripping of markdown codeblocks before parsing the string into a dictionary.

3. **Smooth UI State Updates:**
   - **Challenge:** Streamlit re-runs scripts top-to-bottom on each interaction, potentially resetting chat history.
   - **Solution:** Leveraged `st.session_state` to decouple the continuous backend connection (chat session) from the transient UI rendering, maintaining memory perfectly.
