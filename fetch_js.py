import requests

url = "http://debug-marathon-alb-1798040122.ap-southeast-1.elb.amazonaws.com/js/admin.js"
print(f"Fetching {url}...")
try:
    r = requests.get(url)
    with open("admin_script.js", "w", encoding="utf-8") as f:
        f.write(r.text)
    print("Saved to admin_script.js")
except Exception as e:
    print(f"Error: {e}")
