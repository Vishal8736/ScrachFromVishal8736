import requests
from colorama import Fore, Style, init
from urllib3.exceptions import InsecureRequestWarning

# --- CONFIG ---
init(autoreset=True)
requests.packages.urllib3.disable_warnings(category=InsecureRequestWarning)

# Target URL (Note: We changed wp-login.php to xmlrpc.php)
BASE_URL = "https://everphone.com"
XMLRPC_URL = f"{BASE_URL}/xmlrpc.php"

def check_xmlrpc_status():
    print(Fore.CYAN + Style.BRIGHT + f"""
    ===================================================
       GHOST PROTOCOL SCANNER (XML-RPC Check)
       Target: {XMLRPC_URL}
    ===================================================
    """)

    # Step 1: Check if the file exists (GET Request)
    print(Fore.YELLOW + "[*] Checking existence of xmlrpc.php...")
    try:
        resp = requests.get(XMLRPC_URL, verify=False, timeout=10)
        
        if resp.status_code == 404:
            print(Fore.RED + "[-] XML-RPC not found (404). Server is secure against this vector.")
            return False
        elif resp.status_code == 405:
            print(Fore.BLUE + "[*] Method Not Allowed (405). This is GOOD. It means the file exists.")
            print(Fore.BLUE + "    Now trying to send a valid POST payload...")
        elif resp.status_code == 200:
             print(Fore.BLUE + "[*] XML-RPC file found (200 OK).")
        else:
             print(Fore.YELLOW + f"[?] Unexpected Status: {resp.status_code}")

    except Exception as e:
        print(Fore.RED + f"[-] Connection Failed: {e}")
        return False

    # Step 2: Send a Payload (system.listMethods)
    # Yeh command server se poochta hai: "Tum kya kya kar sakte ho?"
    
    payload = """
    <methodCall>
      <methodName>system.listMethods</methodName>
      <params></params>
    </methodCall>
    """
    
    headers = {'Content-Type': 'application/xml'}
    
    print(Fore.YELLOW + "\n[*] Sending XML Payload (system.listMethods)...")
    try:
        # XML-RPC always uses POST
        resp = requests.post(XMLRPC_URL, data=payload, headers=headers, verify=False, timeout=10)
        
        # Analysis
        if resp.status_code == 200 and "methodResponse" in resp.text:
            print(Fore.GREEN + Style.BRIGHT + "[+] VULNERABILITY CONFIRMED: XML-RPC is Active!")
            
            # Check for dangerous methods
            if "wp.getUsersBlogs" in resp.text:
                print(Fore.GREEN + "    └── [CRITICAL] Bruteforce Amplification Possible")
            if "pingback.ping" in resp.text:
                print(Fore.GREEN + "    └── [CRITICAL] Pingback DDoS Possible")
                
            print(Fore.WHITE + f"\n[+] Server Response Snippet:\n{resp.text[:200]}...")
            return True
            
        elif resp.status_code == 403:
            print(Fore.RED + "[-] WAF Blocked the XML Request (403 Forbidden).")
        else:
            print(Fore.RED + f"[-] Failed. Status: {resp.status_code}")
            
    except Exception as e:
        print(Fore.RED + f"[-] Error sending payload: {e}")

if __name__ == "__main__":
    check_xmlrpc_status()
