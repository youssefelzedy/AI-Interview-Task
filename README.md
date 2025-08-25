# Interview AI Task

## Setup

### Using Docker

1. **Clone the repository**
   ```bash
   git clone https://github.com/youssefelzedy/AI-Interview-Task.git
   cd AI-Interview-Task
   ```
2. **Install Docker** (if not already installed)
3. **Build and run the app:**
   ```sh
   docker build -t interview-ai-app .
   docker run --rm -it -p 8000:8000 interview-ai-app
   ```
   The API will be available at `http://0.0.0.0:8000/`

### Basic Install (No Docker)

1. **Clone the repository**

   ```bash
   git clone https://github.com/youssefelzedy/AI-Interview-Task.git
   cd AI-Interview-Task
   ```

2. **Install Python 3.12+** (if not already installed)
3. **Create a virtual environment (recommended):**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

4. **Install dependencies:**

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
```

5. **Run the server:**

```bash
uvicorn server:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://0.0.0.0:8000/`

---

## Example Requests

### 1. Ingest Data

**POST** `http://0.0.0.0:8000/ingest`

**Request:**

```json
{
  "text": "Hi, I’m Ahmed from Nile Real Estate, we need a dashboard for sales KPIs next month. Phone 01012345678, email ahmed@nile.com"
}
```

**Response:**

```json
{
  "received": {
    "name": "Ahmed",
    "company": "Nile Real Estate Nile Real Estate ",
    "phone": "01012345678",
    "email": "ahmed@nile.com",
    "date": "next month",
    "intent": "LEAD",
    "department": "Sales"
  }
}
```

---

### 2. Auto Action

**POST** `http://0.0.0.0:8000/auto-action`

**Request:**

```json
{
  "received": {
    "name": "Ahmed",
    "company": "Nile Real Estate ",
    "phone": "01012345678",
    "email": "ahmed@nile.com",
    "date": "next month",
    "intent": "LEAD",
    "department": "Sales"
  }
}
```

**Response:**

```json
{
  "action": "create",
  "file": "crm_lead_1756114378.json"
}
```

---

### 3. Health Check

**GET** `http://0.0.0.0:8000/health`

**Response:**

```json
{
  "status": "OK",
  "data": {
    "LEAD": 2,
    "SUPPORT": 0,
    "INVOICE": 0,
    "OPS": 0
  }
}
```
