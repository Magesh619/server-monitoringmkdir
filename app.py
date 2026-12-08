
from flask import Flask, jsonify
from datetime import datetime
import platform
import os

app = Flask(__name__)


@app.route("/")
def home():
    return """
    <html>
    <head>
        <title>Infrastructure Monitoring</title>
        <style>
            body {
                font-family: Arial;
                background: #eef2f7;
                text-align: center;
                padding: 50px;
            }
            .card {
                background: white;
                padding: 30px;
                margin: auto;
                max-width: 550px;
                border-radius: 12px;
                box-shadow: 0 2px 10px #ccc;
            }
            .status {
                color: green;
                font-weight: bold;
            }
        </style>
    </head>
    <body>
        <div class="card">
            <h1>Infrastructure Monitoring Dashboard</h1>
            <h2 class="status">Application is Running</h2>
            <p>Server: """ + platform.node() + """</p>
            <p>Operating System: """ + platform.system() + """</p>
            <p>Python Version: """ + platform.python_version() + """</p>
            <p>Deployment: Jenkins CI/CD</p>
            <p>Time: """ + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + """</p>
            <p><a href="/health">Check Application Health</a></p>
        </div>
    </body>
    </html>
    """


@app.route("/health")
def health():
    return jsonify({
        "status": "UP",
        "application": "Infrastructure Monitoring",
        "server": platform.node()
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
