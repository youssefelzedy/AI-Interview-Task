from fastapi import FastAPI
import re
import time
import json

app = FastAPI()

names_markers = ["i’m", "i am", "my name is"]
company_markers = ["from", "at", "working in"]
date_markers = ["next", "last"]
sentence_moved_on = ["we", "need", "and", "to", "for", "the", "our", "is", "am", "i"]

intent_rules = [
   {"keywords": ["need", "interested", "want", "looking for", "desire", "crave"], "intent": "LEAD"},
   {"keywords": ["help", "issue", "problem", "support", "assistance", "bug", "ticket"], "intent": "SUPPORT"},
   {"keywords": ["invoice", "payment", "billing", "accounting", "finance"], "intent": "INVOICE"}
]

name = ""
company = ""
phone = ""
email = ""
date = ""

intent = ""
department = ""

LEAD = 0
SUPPORT = 0
INVOICE = 0
OPS = 0

# POST /ingest
@app.post("/ingest")
def ingest_data(data: dict):
   body_text = data.get("text").split(" ")
   
   global name
   global company
   global phone
   global email
   global date
   
   global intent
   global department

   global LEAD
   global SUPPORT
   global INVOICE
   global OPS

   # Get Name from body_text
   for i, token in enumerate(body_text):
      if token.lower() in names_markers:
         if i + 1 < len(body_text):
               name = body_text[i + 1].strip(",.")
         break

   # Get Company Name from body_text
   for i, token in enumerate(body_text):
      if token in company_markers:
         for j in range(i + 1, len(body_text)):
            if body_text[j].lower() in sentence_moved_on:
               break
            company += body_text[j].strip(",.") + " "
         break
      
   # Get Phone Number and Email from body_text
   phone_re = re.compile(r'\b(010|012|015)\d{8}\b')
   email_re = re.compile(r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}\b')

   for token in body_text:
       if phone_re.match(token):
           phone = token.strip(",.")
       if email_re.match(token):
           email = token.strip(",.")
           
   # Get the Date from the body_text
   data_re = re.compile(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b')

   for i, token in enumerate(body_text):
      if token.lower() == "tomorrow" or token.lower() == "today" or token.lower() == "yesterday":
         date = token.capitalize()
      elif token.lower() in date_markers:
         date = body_text[i].strip(",.") + " " + body_text[i + 1].strip(",.")
      else:
         if data_re.match(token):
            date = token.strip(",")

   # Intent Classification
   intent = "OTHER"
   counter = {
       "LEAD": 0,
       "SUPPORT": 0,
       "INVOICE": 0
   }
   for rule in intent_rules:
       if any(keyword in body_text for keyword in rule["keywords"]):
           counter[rule["intent"]] += 1

   if any(counter.values()):
       intent = max(counter, key=counter.get)

   # Department Classification
   if intent == "LEAD":
      department = "Sales"
      LEAD += 1
   elif intent == "SUPPORT":
      department = "Support"
      SUPPORT += 1
   elif intent == "INVOICE":
      department = "Finance"
      INVOICE += 1
   else:
      department = "Ops"
      OPS += 1

   print(f"Extracted name: {name}")
   print(f"Extracted company: {company}")
   print(f"Extracted phone: {phone}")
   print(f"Extracted email: {email}")
   print(f"Extracted date: {date}")
   print(f"Determined intent: {intent}")
   print(f"Determined department: {department}")

   # make a Response
   response = {
       "name": name,
       "company": company,
       "phone": phone,
       "email": email,
       "date": date,
       "intent": intent,
       "department": department
   }

   return {"received": response}

# POST /auto-action
@app.post("/auto-action")
def auto_action(data: dict):
   '''
   Automatically perform actions based on the intent extracted from the incoming data:
      - Always return which action fired.
         -> If intent=LEAD → create crm_lead_{timestamp}.json with the extracted fields.
         -> If intent=INVOICE → create finance_task_{timestamp}.json.
         -> If intent=SUPPORT → append a line to support_queue.log.
   '''


   text_file = data.get("received")
   get_intent = text_file.get("intent")
   response = {}

   if get_intent == "LEAD":
      filename = f"crm_lead_{int(time.time())}.json"
      with open(filename, "w") as f:
         json.dump(text_file, f)
      response = {"action": "create", "file": filename}
   elif get_intent == "INVOICE":
      filename = f"finance_task_{int(time.time())}.json"
      with open(filename, "w") as f:
         json.dump(text_file, f)
      response = {"action": "create", "file": filename}
   elif get_intent == "SUPPORT":
      with open("support_queue.log", "a") as f:
         f.write(json.dumps(text_file) + "\n")
      response = {"action": "append", "file": "support_queue.log"}

   return response

# GET /health
@app.get("/health")
def health_check():
   res = {
      "LEAD": LEAD,
      "SUPPORT": SUPPORT,
      "INVOICE": INVOICE,
      "OPS": OPS
   }
   return {"status": "OK", "data": res}