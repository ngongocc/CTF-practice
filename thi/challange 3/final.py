import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
DOMAIN = "https://5188c3d2-0940-4a8a-a3b3-0d32b3e1bc4a.222.255.138.122.nip.io/"

trigger = "0000000010010000001111000011001111100110000100000010101010011000"

r = requests.post(
    DOMAIN + "/api/verify",
    json={"trigger": trigger},
    verify=False 
)

print(r.status_code)
print(r.text)
