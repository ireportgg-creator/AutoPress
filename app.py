"""
AutoPress Flask 메인 앱
"""
from flask import Flask, render_template, jsonify
from database import init_db, get_session
from models import 거래처, 인쇄물종류, 기계, 후가공종류, 작업, 용지
from modules.견적 import 견적_bp

app = Flask(__name__)
app.secret_key = "autopress-dev-key"
app.register_blueprint(견적_bp)


@app.route("/")
def index():
    db = get_session()
    stats = {
        "거래처": db.query(거래처).count(),
        "인쇄물종류": db.query(인쇄물종류).count(),
        "기계": db.query(기계).count(),
        "후가공종류": db.query(후가공종류).count(),
        "작업": db.query(작업).count(),
        "용지": db.query(용지).count(),
    }
    db.close()
    return render_template("base.html", stats=stats)


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "AutoPress"})


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
