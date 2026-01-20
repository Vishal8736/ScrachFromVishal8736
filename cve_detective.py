import sys
from colorama import Fore, Style, init

# --- SETUP ---
init(autoreset=True)

# The data you extracted (Hardcoded for analysis)
FOUND_PLUGINS = [
    {"name": "jet-engine", "ver": "3.8.0", "target": "https://go.everphone.com"},
    {"name": "elementor", "ver": "3.33.4", "target": "https://go.everphone.com"},
    {"name": "jet-menu", "ver": "5.12.0", "target": "https://go.everphone.com"},
    {"name": "jet-elements", "ver": "2.7.12.1", "target": "https://go.everphone.com"},
    {"name": "ocean-extra", "ver": "6.9", "target": "https://go.everphone.com"},
    {"name": "ocean-extra", "ver": "2.5.2", "target": "https://apps.everphone.com"}, # SUSPICIOUS
    {"name": "elementor-pro", "ver": "3.33.2", "target": "https://go.everphone.com"},
    {"name": "page-links-to", "ver": "3.3.7", "target": "https://apps.everphone.com"},
    {"name": "jet-tricks", "ver": "1.5.9", "target": "https://go.everphone.com"},
    {"name": "jet-search", "ver": "1.8.7", "target": "https://go.everphone.com"},
    {"name": "wp-post-views", "ver": "1.21", "target": "https://apps.everphone.com"}, # OLD
    {"name": "connect-polylang-elementor", "ver": "2.5.4", "target": "https://go.everphone.com"},
    {"name": "borlabs-cookie", "ver": "3.3.22", "target": "https://go.everphone.com"},
]

# Database of Critical Vulnerability Thresholds
# Format: "plugin_name": "secure_version"
# If found version is LOWER than secure_version -> VULNERABLE
KNOWN_VULNS = {
    "elementor-pro": "3.18.0",   # Older versions had Critical RCE
    "elementor": "3.18.0",       # Older versions had XSS/RCE
    "jet-engine": "3.0.0",       # SQL Injection in 2.x
    "ocean-extra": "2.2.19",     # Critical Privilege Escalation
    "wp-post-views": "1.75",     # 1.21 is ANCIENT (XSS Risk)
    "page-links-to": "3.3.4",    # Link Injection
    "jet-elements": "2.6.0"      # Stored XSS
}

def compare_versions(found_v, secure_v):
    # Simple version comparator logic
    try:
        f_parts = [int(x) for x in found_v.split('.')]
        s_parts = [int(x) for x in secure_v.split('.')]
        
        # Normalize lengths
        while len(f_parts) < len(s_parts): f_parts.append(0)
        while len(s_parts) < len(f_parts): s_parts.append(0)
        
        return f_parts < s_parts # Returns True if Found is Older (Vulnerable)
    except:
        return False # If parsing fails, assume safe to avoid false positive

def analyze_cves():
    print(Fore.CYAN + Style.BRIGHT + """
    =======================================================
       CVE DETECTIVE (Vulnerability Mapper)
    =======================================================
    """)
    
    vuln_found = False

    for plugin in FOUND_PLUGINS:
        name = plugin['name']
        version = plugin['ver']
        target = plugin['target']
        
        if name in KNOWN_VULNS:
            secure_ver = KNOWN_VULNS[name]
            is_vulnerable = compare_versions(version, secure_ver)
            
            if is_vulnerable:
                vuln_found = True
                print(Fore.RED + Style.BRIGHT + f"[!!!] CRITICAL VULNERABILITY DETECTED: {name}")
                print(Fore.RED + f"      Target: {target}")
                print(Fore.RED + f"      Installed: {version} | Fixed In: {secure_ver}")
                print(Fore.YELLOW + f"      Action: Search for '{name} {version} exploit'")
                print("-" * 50)
            else:
                pass 
                # print(Fore.GREEN + f"[+] Secure: {name} {version} (Patched)")
        
        # Specific check for ancient plugins
        if name == "wp-post-views" and float(version) < 1.60:
             print(Fore.RED + Style.BRIGHT + f"[!!!] ABANDONWARE DETECTED: {name}")
             print(Fore.RED + f"      Target: {target}")
             print(Fore.RED + f"      Installed: {version} (Very Old)")
             print(Fore.YELLOW + f"      Risk: High (Unpatched XSS potential)")
             print("-" * 50)
             vuln_found = True

    if not vuln_found:
        print(Fore.GREEN + "[*] All identified plugins appear to be updated beyond major known exploits.")
        print(Fore.WHITE + "    However, 0-days or configuration errors might still exist.")
    else:
        print(Fore.CYAN + "\n[*] Analysis Complete. Focus on the RED items above.")

if __name__ == "__main__":
    analyze_cves()

