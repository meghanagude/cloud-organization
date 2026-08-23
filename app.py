from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/about")
def about():
    return """
    <h1>Cloud-Based Organization Management System</h1>
    <p>This application is deployed on the cloud using Render.</p>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)