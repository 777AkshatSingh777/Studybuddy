import os
from flask import Flask, render_template_string, request, jsonify
from google import genai
app = Flask(__name__)

# Configure Google Gemini AI
# Tip: Get a free API key from Google AI Studio. 
# You can paste your key string directly here for local testing: 'AIzaSy...'
GOOGLE_API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=GOOGLE_API_KEY)

# Modern frontend code embedded directly in Python for simplicity
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>StudyBuddy AI</title>
    <style>
        body { 
            font-family: 'Segoe UI', system-ui, sans-serif; 
            background: #f8fafc; 
            color: #0f172a;
            margin: 0;
            padding: 40px 20px;
            text-align: center;
        }
        .container { 
            max-width: 600px; 
            background: white; 
            padding: 30px; 
            margin: 0 auto; 
            border-radius: 16px; 
            box-shadow: 0 4px 20px rgba(0,0,0,0.05); 
        }
        h2 { color: #4f46e5; margin-top: 0; }
        textarea { 
            width: 100%; 
            height: 140px; 
            padding: 12px; 
            border-radius: 8px; 
            border: 1px solid #cbd5e1; 
            font-size: 16px;
            box-sizing: border-box;
            resize: none;
        }
        button { 
            background: #4f46e5; 
            color: white; 
            border: none; 
            padding: 12px 24px; 
            font-size: 16px; 
            font-weight: bold;
            border-radius: 8px; 
            cursor: pointer; 
            margin-top: 15px;
            width: 100%;
            transition: 0.2s;
        }
        button:hover { background: #4338ca; }
        .card { 
            background: #f1f5f9; 
            border-left: 5px solid #4f46e5; 
            padding: 15px; 
            margin-top: 15px; 
            text-align: left; 
            border-radius: 6px; 
        }
        .card h3 { margin: 0 0 5px 0; color: #1e293b; font-size: 16px; }
        .card p { margin: 0; color: #475569; }
    </style>
</head>
<body>
    <div class="container">
        <h2>🎓 StudyBuddy AI Flashcards</h2>
        <p>Paste your school notes below, and Python will generate study flashcards!</p>
        <textarea id="notes" placeholder="Example: Mitochondria are known as the powerhouses of the cell. They generate most of the chemical energy needed to power the cell's biochemical reactions..."></textarea>
        <button onclick="generateCards()">Generate Flashcards ✨</button>
        <div id="results"></div>
    </div>

    <script>
        async function generateCards() {
            const notesText = document.getElementById('notes').value.trim();
            const resultsDiv = document.getElementById('results');
            
            if(!notesText) { alert("Please paste some notes first!"); return; }
            resultsDiv.innerHTML = "<p>AI is reading your notes... 🧠</p>";

            try {
                const response = await fetch('/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ notes: notesText })
                });
                const data = await response.json();
                resultsDiv.innerHTML = ""; 

                if (data.error) {
                    resultsDiv.innerHTML = `<p style="color:red;">Error: ${data.error}</p>`;
                    return;
                }

                data.cards.forEach(card => {
                    resultsDiv.innerHTML += `
                        <div class="card">
                            <h3>❓ Question:</h3>
                            <p>${card.question}</p>
                            <hr style="border:0; height:1px; background:#e2e8f0; margin:10px 0;">
                            <h3>💡 Answer:</h3>
                            <p><strong>${card.answer}</strong></p>
                        </div>
                    `;
                });
            } catch (err) {
                resultsDiv.innerHTML = "<p style='color:red;'>Failed to connect to Python backend.</p>";
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/generate', methods=['POST'])
def generate_cards():
    user_data = request.get_json()
    user_notes = user_data.get('notes', '')

    try:
        
        # Guide the AI model to output content in a clean parseable template
        prompt = f"""
        You are a school study helper. Read the notes below and break them down into 3 clear Q&A flashcards.
        Format your response exactly like this template, separated by double dashes:
        Question: What are mitochondria?
        Answer: The powerhouse of the cell.
        --
        Question: What do they generate?
        Answer: Chemical energy.

        Notes:
        {user_notes}
        """
        
        response = client.models.generate_content(
    model='gemini-3.5-flash',
    contents=prompt
)
        raw_text = response.text

        # Parse raw text blocks into individual dictionaries
        flashcards = []
        blocks = raw_text.strip().split('--')
        for block in blocks:
            lines = block.strip().split('\n')
            q, a = "", ""
            for line in lines:
                if line.strip().startswith("Question:"):
                    q = line.replace("Question:", "").strip()
                elif line.strip().startswith("Answer:"):
                    a = line.replace("Answer:", "").strip()
            if q and a:
                flashcards.append({"question": q, "answer": a})

        return jsonify({"cards": flashcards})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)