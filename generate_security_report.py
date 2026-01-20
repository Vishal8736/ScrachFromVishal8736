import datetime
import os

# --- REPORT CONFIGURATION ---
TARGET_SITE = "https://everphone.com" # Sirf reference ke liye
REPORT_FILENAME = "Security_Scan_Report.html"

# Yahan par aap apni CONFIRMED vulnerabilities dalein
# False positives ko yahan mat daliye.
vulnerabilities = [
    {
        "title": "Potential False Positive: Admin Keyword",
        "severity": "Info",
        "description": "The scanner detected the word 'admin' on the login page. This is likely standard UI text and not a leak.",
        "evidence": "Found 'admin' in response body of wp-login.php",
        "remediation": "Manual verification required to confirm if sensitive data is actually exposed."
    },
    {
        "title": "OPTIONS Method Enabled",
        "severity": "Low",
        "description": " The HTTP OPTIONS method is enabled, which helps attackers map the API.",
        "evidence": "Status: 200 OK for OPTIONS request.",
        "remediation": "Disable unused HTTP methods in web server configuration."
    }
]

def generate_html_report():
    print(f"[*] Generating Report for {TARGET_SITE}...")
    
    # HTML Template
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Security Scan Report - {TARGET_SITE}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; background-color: #f4f4f4; }}
            .container {{ background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }}
            h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
            .meta {{ color: #7f8c8d; margin-bottom: 20px; }}
            .vuln-card {{ border: 1px solid #ddd; padding: 15px; margin-bottom: 15px; border-left: 5px solid; background: #fff; }}
            .critical {{ border-left-color: #e74c3c; }}
            .high {{ border-left-color: #e67e22; }}
            .medium {{ border-left-color: #f1c40f; }}
            .low {{ border-left-color: #3498db; }}
            .info {{ border-left-color: #95a5a6; }}
            h3 {{ margin-top: 0; }}
            .label {{ font-weight: bold; color: #555; }}
            .footer {{ margin-top: 30px; font-size: 0.8em; text-align: center; color: #aaa; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Security Assessment Report</h1>
            <div class="meta">
                <p><span class="label">Target:</span> {TARGET_SITE}</p>
                <p><span class="label">Date:</span> {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
                <p><span class="label">Scanner:</span> Custom Python Heuristic Engine</p>
            </div>

            <h2>Findings Summary</h2>
    """

    # Loop through vulnerabilities
    if not vulnerabilities:
        html_content += "<p>No vulnerabilities found during the scan.</p>"
    else:
        for vuln in vulnerabilities:
            # Color coding class based on severity
            severity_class = vuln['severity'].lower()
            if severity_class not in ['critical', 'high', 'medium', 'low', 'info']:
                severity_class = 'info'

            html_content += f"""
            <div class="vuln-card {severity_class}">
                <h3>[{vuln['severity']}] {vuln['title']}</h3>
                <p><span class="label">Description:</span> {vuln['description']}</p>
                <p><span class="label">Evidence:</span> <code>{vuln['evidence']}</code></p>
                <p><span class="label">Remediation:</span> {vuln['remediation']}</p>
            </div>
            """

    # Footer
    html_content += """
            <div class="footer">
                Generated automatically by Python Reporting Tool.
                <br>Confidential Document.
            </div>
        </div>
    </body>
    </html>
    """

    # File Writing
    with open(REPORT_FILENAME, "w") as f:
        f.write(html_content)
    
    print(f"[+] Report generated successfully: {os.path.abspath(REPORT_FILENAME)}")
    print("[*] Open this file in your browser to view and print as PDF.")

if __name__ == "__main__":
    generate_html_report()
