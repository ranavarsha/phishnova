from flask import Flask, request, render_template_string
import sqlite3

app = Flask(__name__)

# Load HTML
with open("index.html", "r", encoding="utf-8") as f:
    html_template = f.read()

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect('data.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (url TEXT, result TEXT, score INTEGER)''')
    conn.commit()
    conn.close()

init_db()

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template_string(html_template)

# ---------------- PREDICT ----------------
@app.route("/predict", methods=["POST"])
def predict():
    url = request.form["url"].strip().lower()

    score = 0

    # 🔥 Improved Detection Logic
    if not url.startswith("https"):
        score += 1
    if len(url) > 50:
        score += 1
    if "@" in url:
        score += 2
    if "-" in url:
        score += 1
    if url.count('.') > 3:
        score += 2

    keywords = ["login", "verify", "bank", "secure", "update"]
    for word in keywords:
        if word in url:
            score += 1

    # Final decision
    if score >= 4:
        result = "🚨 Phishing Website"
    else:
        result = "✅ Legitimate Website"

    # Save to DB
    conn = sqlite3.connect('data.db')
    c = conn.cursor()
    c.execute("INSERT INTO history VALUES (?, ?, ?)", (url, result, score))
    conn.commit()
    conn.close()

    return render_template_string(html_template, prediction_text=result, score=score)

# ---------------- HISTORY ----------------
@app.route("/history")
def history():
    conn = sqlite3.connect('data.db')
    c = conn.cursor()
    c.execute("SELECT * FROM history")
    data = c.fetchall()
    conn.close()

    return render_template_string("""
    <h2 style="text-align:center;">📜 History</h2>
    <div style="width:400px; margin:auto;">
    {% for row in data %}
        <p>{{ row[0] }} → {{ row[1] }} (Score: {{ row[2] }})</p>
    {% endfor %}
    </div>
    <br><div style="text-align:center;">
    <a href="/">⬅ Back</a>
    </div>
    """, data=data)

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect('data.db')
    c = conn.cursor()

    total = c.execute("SELECT COUNT(*) FROM history").fetchone()[0]
    phishing = c.execute("SELECT COUNT(*) FROM history WHERE result LIKE '%Phishing%'").fetchone()[0]
    safe = total - phishing

    conn.close()

    return render_template_string(f"""
    <div style="
        font-family: Arial;
        text-align: center;
        padding: 30px;
        background: linear-gradient(120deg, #0f2725, #204341, #2c645b);
        height: 100vh;
        color: white;
    ">
        <div style="
            background: white;
            color: black;
            width: 350px;
            margin: auto;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.3);
        ">
            <h2>📊 Dashboard</h2>

            <p><b>Total:</b> {total}</p>
            <p><b>Phishing:</b> {phishing}</p>
            <p><b>Safe:</b> {safe}</p>

            <h3>Phishing vs Safe</h3>

            <div style="width:250px; margin:auto;">
                <canvas id="chart" width="200" height="200"></canvas>
            </div>

            <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
            <script>
            new Chart(document.getElementById('chart'), {{
                type: 'pie',
                data: {{
                    labels: ['Safe', 'Phishing'],
                    datasets: [{{
                        data: [{safe}, {phishing}],
                        backgroundColor: ['#28a745', '#dc3545']
                    }}]
                }},
                options: {{
                    responsive: false
                }}
            }});
            </script>

            <br>
            <a href="/" style="text-decoration:none; font-weight:bold;">⬅ Back</a>
        </div>
    </div>
    """)

if __name__ == "__main__":
    app.run(debug=True)