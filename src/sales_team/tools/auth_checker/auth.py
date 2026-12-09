import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request



SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",   
    "https://www.googleapis.com/auth/gmail.compose",    
    "https://www.googleapis.com/auth/gmail.modify", 
]

async def get_auth_credentials():
  cred = None
  if os.path.exists(path="token.json"):
    cred = Credentials.from_authorized_user_file("token.json", SCOPES)
  
  if not cred or not cred.valid:
    if cred and cred.expired and cred.refresh_token:
      cred.refresh(Request())
    else:
      flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file="credentials.json", scopes=SCOPES)
      cred = flow.run_local_server(ports=0, access_type="offline", prompt="consent")
    
    with open("token.json", "w") as f:
      f.write(cred.to_json())
  return cred.token