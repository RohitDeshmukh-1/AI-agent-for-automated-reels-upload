from flask import Flask, request, render_template_string, redirect
import subprocess, os, logging

app = Flask(__name__)

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>Review Today's Reel Script</title>
  <style>
    body { font-family: sans-serif; max-width: 600px; margin: 60px auto; padding: 20px; }
    textarea { width: 100%; height: 200px; font-size: 16px; padding: 12px; }
    button { padding: 12px 24px; font-size: 16px; margin: 8px; cursor: pointer; }
    .approve { background: #22c55e; color: white; border: none; border-radius: 6px; }
    .reject  { background: #ef4444; color: white; border: none; border-radius: 6px; }
    .word-count { color: #666; font-size: 14px; margin-top: 4px; }
  </style>
</head>
<body>
  <h2>Today's AI Reel Script</h2>
  <p class="word-count">Word count: {{ script.split()|length if script else 0 }} words</p>
  <form method="POST" action="/submit">
    <textarea name="script" oninput="document.querySelector('.word-count').textContent = 'Word count: ' + this.value.trim().split(/\s+/).length + ' words'">{{ script }}</textarea>
    <br>
    <button type="submit" name="action" value="approve" class="approve">Approve & Generate Reel</button>
    <button type="submit" name="action" value="reject" class="reject">Reject (regenerate)</button>
  </form>
</body>
</html>
"""

@app.route("/")
def index():
    if os.path.exists("scripts/today_script.txt"):
        with open("scripts/today_script.txt", encoding="utf-8") as f:
            script = f.read()
    else:
        script = "No script found."
    return render_template_string(HTML, script=script)

@app.route("/submit", methods=["POST"])
def submit():
    action = request.form["action"]
    script = request.form["script"]
    if action == "approve":
        logger.info("Script APPROVED. Triggering voiceover & video generation...")
        with open("scripts/approved_script.txt", "w", encoding="utf-8") as f:
            f.write(script)
        # Trigger next steps
        subprocess.Popen(["python", "run_pipeline.py", "--from-voice"], shell=True)
        return "<h2>Approved! Reel is being generated...</h2><p>Check your terminal for progress. (You can close this tab now.)</p>"
    else:
        logger.info("Script REJECTED. Regenerating with AI...")
        # Regenerate
        subprocess.run(["python", "scripts/generate_script.py"], shell=True)
        return redirect("/")

if __name__ == "__main__":
    if not os.path.exists("review"):
        os.makedirs("review")
    logger.info("Starting local review server at http://localhost:5000")
    app.run(port=5000, debug=True)
