import os
from flask import Flask, request, jsonify, render_template_string
from groq import Groq

app = Flask(__name__)

# ─────────────────────────────────────────
#   Groq API Key
#   Developed by: Shahid Roshan
# ─────────────────────────────────────────
GROQ_API_KEY = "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"
client = Groq(api_key=GROQ_API_KEY)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AI Resume Analyzer — Shahid Roshan</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }

    body {
      font-family: 'Segoe UI', sans-serif;
      background: #0a0a0f;
      color: #e0e0f0;
      min-height: 100vh;
      padding: 2rem 1rem;
    }

    .container {
      max-width: 800px;
      margin: 0 auto;
    }

    .header {
      text-align: center;
      margin-bottom: 2.5rem;
    }

    h1 {
      font-size: 2rem;
      font-weight: 800;
      color: #00ff88;
      margin-bottom: 0.3rem;
    }

    .by {
      font-size: 0.85rem;
      color: #444;
    }

    .by span { color: #00ff88; }

    .card {
      background: #13131f;
      border: 1px solid #1e1e35;
      border-radius: 16px;
      padding: 1.8rem;
      margin-bottom: 1.5rem;
    }

    .card-title {
      font-size: 0.75rem;
      color: #00ff88;
      letter-spacing: 2px;
      text-transform: uppercase;
      margin-bottom: 1rem;
    }

    textarea {
      width: 100%;
      height: 200px;
      background: #0a0a15;
      border: 1px solid #1e1e35;
      border-radius: 10px;
      color: #e0e0f0;
      padding: 1rem;
      font-size: 0.9rem;
      font-family: 'Segoe UI', sans-serif;
      resize: vertical;
      outline: none;
      transition: border-color 0.3s;
    }

    textarea:focus { border-color: #00ff88; }

    textarea::placeholder { color: #333; }

    .btn {
      width: 100%;
      padding: 1rem;
      background: #00ff88;
      color: #000;
      border: none;
      border-radius: 10px;
      font-size: 1rem;
      font-weight: 700;
      cursor: pointer;
      margin-top: 1rem;
      transition: all 0.2s;
    }

    .btn:hover {
      transform: translateY(-2px);
      box-shadow: 0 0 25px rgba(0,255,136,0.4);
    }

    .btn:disabled {
      background: #1e1e35;
      color: #444;
      cursor: not-allowed;
      transform: none;
      box-shadow: none;
    }

    .result-card {
      display: none;
      background: #13131f;
      border: 1px solid #00ff8830;
      border-radius: 16px;
      padding: 1.8rem;
      margin-bottom: 1.5rem;
    }

    .result-card.show { display: block; }

    .score-box {
      display: flex;
      align-items: center;
      gap: 1.5rem;
      margin-bottom: 1.5rem;
      padding: 1rem;
      background: #0a0a15;
      border-radius: 10px;
      border: 1px solid #1e1e35;
    }

    .score-num {
      font-size: 3rem;
      font-weight: 800;
      color: #00ff88;
      font-family: monospace;
      min-width: 80px;
      text-align: center;
    }

    .score-label {
      font-size: 0.8rem;
      color: #555;
      text-transform: uppercase;
      letter-spacing: 1px;
    }

    .score-msg {
      font-size: 1rem;
      color: #e0e0f0;
      margin-top: 0.3rem;
    }

    .section {
      margin-bottom: 1.2rem;
    }

    .section h3 {
      font-size: 0.8rem;
      color: #00ff88;
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 0.6rem;
      padding-bottom: 0.4rem;
      border-bottom: 1px solid #1e1e35;
    }

    .section p {
      font-size: 0.9rem;
      color: #ccc;
      line-height: 1.7;
    }

    .tag-list {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-top: 0.5rem;
    }

    .tag {
      padding: 0.3rem 0.8rem;
      border-radius: 20px;
      font-size: 0.78rem;
      font-weight: 600;
    }

    .tag-green {
      background: rgba(0,255,136,0.1);
      border: 1px solid rgba(0,255,136,0.3);
      color: #00ff88;
    }

    .tag-red {
      background: rgba(255,80,80,0.1);
      border: 1px solid rgba(255,80,80,0.3);
      color: #ff6060;
    }

    .tag-blue {
      background: rgba(68,136,255,0.1);
      border: 1px solid rgba(68,136,255,0.3);
      color: #88aaff;
    }

    .loading {
      display: none;
      text-align: center;
      padding: 2rem;
      color: #00ff88;
    }

    .loading.show { display: block; }

    .spinner {
      width: 40px;
      height: 40px;
      border: 3px solid #1e1e35;
      border-top-color: #00ff88;
      border-radius: 50%;
      animation: spin 0.8s linear infinite;
      margin: 0 auto 1rem;
    }

    @keyframes spin {
      to { transform: rotate(360deg); }
    }

    .footer {
      text-align: center;
      font-size: 0.75rem;
      color: #333;
      margin-top: 2rem;
    }

    .footer span { color: #00ff8860; }
  </style>
</head>
<body>
  <div class="container">

    <div class="header">
      <h1>🤖 AI Resume Analyzer</h1>
      <div class="by">Developed by <span>Shahid Roshan</span> — AI Automation Project</div>
    </div>

    <div class="card">
      <div class="card-title">Paste Your Resume</div>
      <textarea id="resumeText" placeholder="Paste your resume text here...

Example:
Name: John Doe
Skills: Python, JavaScript, React...
Experience: 2 years at XYZ company...
Education: BS Computer Science..."></textarea>
      <button class="btn" id="analyzeBtn" onclick="analyzeResume()">
        🔍 Analyze My Resume
      </button>
    </div>

    <div class="loading" id="loading">
      <div class="spinner"></div>
      <p>AI is analyzing your resume...</p>
    </div>

    <div class="result-card" id="resultCard">
      <div class="card-title">📊 Analysis Result</div>

      <div class="score-box">
        <div>
          <div class="score-label">Resume Score</div>
          <div class="score-num" id="scoreNum">--</div>
        </div>
        <div>
          <div class="score-msg" id="scoreMsg"></div>
        </div>
      </div>

      <div class="section">
        <h3>✅ Strong Skills Found</h3>
        <div class="tag-list" id="strongSkills"></div>
      </div>

      <div class="section">
        <h3>❌ Missing Skills</h3>
        <div class="tag-list" id="missingSkills"></div>
      </div>

      <div class="section">
        <h3>💡 Suggestions to Improve</h3>
        <p id="suggestions"></p>
      </div>

      <div class="section">
        <h3>🎯 Best Job Roles for You</h3>
        <div class="tag-list" id="jobRoles"></div>
      </div>

      <div class="section">
        <h3>📝 Overall Feedback</h3>
        <p id="feedback"></p>
      </div>
    </div>

    <div class="footer">
      Built with ❤️ by <span>Shahid Roshan</span> | Powered by Groq AI
    </div>

  </div>

  <script>
    async function analyzeResume() {
      const resumeText = document.getElementById('resumeText').value.trim();

      if (!resumeText) {
        alert('Please paste your resume text first!');
        return;
      }

      document.getElementById('analyzeBtn').disabled = true;
      document.getElementById('loading').classList.add('show');
      document.getElementById('resultCard').classList.remove('show');

      try {
        const response = await fetch('/analyze', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ resume: resumeText })
        });

        const data = await response.json();

        if (data.error) {
          alert('Error: ' + data.error);
          return;
        }

        // Show score
        document.getElementById('scoreNum').textContent = data.score + '/10';
        document.getElementById('scoreMsg').textContent = data.score_message;

        // Strong skills
        const strongDiv = document.getElementById('strongSkills');
        strongDiv.innerHTML = '';
        data.strong_skills.forEach(skill => {
          strongDiv.innerHTML += `<span class="tag tag-green">${skill}</span>`;
        });

        // Missing skills
        const missingDiv = document.getElementById('missingSkills');
        missingDiv.innerHTML = '';
        data.missing_skills.forEach(skill => {
          missingDiv.innerHTML += `<span class="tag tag-red">${skill}</span>`;
        });

        // Suggestions
        document.getElementById('suggestions').textContent = data.suggestions;

        // Job roles
        const rolesDiv = document.getElementById('jobRoles');
        rolesDiv.innerHTML = '';
        data.job_roles.forEach(role => {
          rolesDiv.innerHTML += `<span class="tag tag-blue">${role}</span>`;
        });

        // Feedback
        document.getElementById('feedback').textContent = data.feedback;

        document.getElementById('resultCard').classList.add('show');

      } catch (err) {
        alert('Something went wrong. Make sure the server is running!');
      } finally {
        document.getElementById('loading').classList.remove('show');
        document.getElementById('analyzeBtn').disabled = false;
      }
    }
  </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_PAGE)

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        resume_text = data.get('resume', '')

        if not resume_text:
            return jsonify({'error': 'No resume text provided'}), 400

        prompt = f"""
You are an expert resume analyzer. Analyze the following resume and respond ONLY in JSON format.

Resume:
{resume_text}

Respond with this exact JSON structure:
{{
  "score": <number from 1-10>,
  "score_message": "<one line about the score>",
  "strong_skills": ["skill1", "skill2", "skill3"],
  "missing_skills": ["skill1", "skill2", "skill3"],
  "suggestions": "<2-3 sentences on how to improve the resume>",
  "job_roles": ["role1", "role2", "role3"],
  "feedback": "<3-4 sentences of overall honest feedback>"
}}

Return ONLY the JSON. No extra text.
"""

        completion = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=1000
        )

        response_text = completion.choices[0].message.content.strip()

        # Clean JSON
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()

        import json
        result = json.loads(response_text)
        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 45)
    print("  AI Resume Analyzer")
    print("  Developed by: Shahid Roshan")
    print("  Running at: http://localhost:5000")
    print("=" * 45)
    app.run(debug=True, port=5000)
