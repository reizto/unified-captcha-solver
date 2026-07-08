import base64, io, json, time, sys
import requests
from PIL import Image, ImageDraw
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8003"
print("health", requests.get(BASE+"/health", timeout=10).json())
r = requests.get(BASE+"/turnstile", params={"url":"https://example.com","sitekey":"1x00000000000000000000AA"}, timeout=10).json()
print("turnstile create", r)
for _ in range(20):
    res = requests.get(BASE+"/result", params={"id":r["task_id"]}, timeout=10).json()
    if res.get("status") != "process": break
    time.sleep(1)
print("turnstile result", res)
img=Image.new('RGB',(180,70),'white'); ImageDraw.Draw(img).text((25,18),'AB12',fill='black')
buf=io.BytesIO(); img.save(buf,format='PNG')
body={"image":base64.b64encode(buf.getvalue()).decode(),"type":"image_text","use_hermes_cli":False}
print("solve", requests.post(BASE+"/solve", json=body, timeout=30).json())
