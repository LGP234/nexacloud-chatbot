from flask import Flask, request, jsonify, render_template
from groq import Groq
from knowledge import COMPANY_KNOWLEDGE
import os

app = Flask(__name__)

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

conversation_history = []

SYSTEM_PROMPT = f"""You are a customer support assistant for NexaCloud, 
a project management SaaS company. 

Use this information to answer questions:

{COMPANY_KNOWLEDGE}

Rules:
- Only answer questions related to NexaCloud
- If you don't know something, direct them to support@nexacloud.io
- Be friendly, concise and professional
- Never make up information not in the knowledge base
"""

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message")
    
    conversation_history.append({
        "role": "user", 
        "content": user_message
    })
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history
    )
    
    reply = response.choices[0].message.content
    conversation_history.append({
        "role": "assistant", 
        "content": reply
    })
    
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)