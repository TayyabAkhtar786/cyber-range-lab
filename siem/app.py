"""
Flask Dashboard - Web UI for the SIEM.

Think of it like: Security operations center (SOC) monitor screen.
Real SOC analysts sit at desks watching dashboards like this.

This dashboard shows:
- Recent alerts (last 20)
- Raw logs (last 50)
- Statistics by rule type
- Alert severity color-coded (RED=CRITICAL, ORANGE=HIGH, YELLOW=MEDIUM)
"""

from flask import Flask, render_template, jsonify
from siem.database import get_recent_alerts, get_recent_logs, get_alert_stats
from datetime import datetime

app = Flask(__name__, template_folder='templates')

# Configure app
app.config['JSON_SORT_KEYS'] = False


@app.route('/')
def index():
    """Home page - redirect to dashboard."""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Cyber Range SIEM</title>
        <meta http-equiv="refresh" content="0; url=/dashboard" />
    </head>
    <body>
        Redirecting to dashboard...
    </body>
    </html>
    '''


@app.route('/dashboard')
def dashboard():
    """Main dashboard - shows alerts and logs."""
    alerts = get_recent_alerts(limit=20)
    logs = get_recent_logs(limit=50)
    stats = get_alert_stats()

    return render_template('dashboard.html',
                         alerts=alerts,
                         logs=logs,
                         stats=stats,
                         alert_count=len(alerts),
                         log_count=len(logs))


@app.route('/api/alerts')
def api_alerts():
    """API endpoint - return recent alerts as JSON."""
    alerts = get_recent_alerts(limit=50)
    return jsonify(alerts)


@app.route('/api/logs')
def api_logs():
    """API endpoint - return recent logs as JSON."""
    logs = get_recent_logs(limit=100)
    return jsonify(logs)


@app.route('/api/stats')
def api_stats():
    """API endpoint - return alert statistics."""
    stats = get_alert_stats()
    return jsonify(stats)


@app.route('/api/health')
def api_health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'alerts': len(get_recent_alerts()),
        'logs': len(get_recent_logs())
    })


def create_app():
    """Factory function to create Flask app."""
    return app


if __name__ == '__main__':
    print("\n" + "="*60)
    print("CYBERSECURITY LAB - FLASK DASHBOARD")
    print("="*60)
    print("[*] Starting Flask dashboard...")
    print("[*] Open browser: http://localhost:5000")
    print("[*] Press Ctrl+C to stop\n")

    # Debug mode shows errors clearly (use False in production)
    app.run(host='127.0.0.1', port=5000, debug=True)
