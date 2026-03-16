'''
LinkedIntel — app.py
Flask web dashboard for viewing application history and analytics.
Run this separately: python app.py
Then open: http://localhost:5000
'''

##> ------ Rishabh Jain : rishabhsj - Feature (Enhanced Flask Dashboard + Analytics) ------

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from modules.db_handler import init_db, get_all_applications, get_stats, get_applications_today

app = Flask(__name__, template_folder="templates")
CORS(app)


@app.route("/")
def index():
    '''
    Main dashboard page — application history table.
    '''
    applications = get_all_applications(limit=200)
    stats = get_stats()
    return render_template("dashboard/index.html", applications=applications, stats=stats)


@app.route("/analytics")
def analytics():
    '''
    Analytics page with Chart.js visualisations.
    '''
    stats = get_stats()
    return render_template("dashboard/analytics.html", stats=stats)


@app.route("/api/stats")
def api_stats():
    '''
    REST endpoint: application statistics as JSON (used by Chart.js).
    '''
    return jsonify(get_stats())


@app.route("/api/applications")
def api_applications():
    '''
    REST endpoint: all applications as JSON.
    Optional ?status= query param filter.
    '''
    status_filter = request.args.get("status")
    limit = int(request.args.get("limit", 500))
    return jsonify(get_all_applications(status_filter=status_filter, limit=limit))


@app.route("/api/today")
def api_today():
    '''
    REST endpoint: today's applications as JSON.
    '''
    return jsonify(get_applications_today())

##<


if __name__ == "__main__":
    init_db()
    print("LinkedIntel Dashboard running at http://localhost:5000")
    app.run(debug=True, port=5000)
