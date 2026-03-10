# Plivo IVR Demo Application

## Overview

This project demonstrates a multi-level Interactive Voice Response (IVR) system built using Flask and Plivo's Voice API.

The application:

- Initiates an outbound call using Plivo REST API
- Handles multi-level IVR using DTMF input
- Plays publicly hosted audio files
- Bridges calls to a live associate using the Dial verb
- Implements invalid input handling and failure routing logic

This project demonstrates API integration, webhook handling, call flow design, and multi-level branching logic.

---

## System Architecture

1. User enters a destination phone number via a simple web interface.
2. Flask backend triggers an outbound call using `client.calls.create()`.
3. Plivo answers the call and requests call instructions from the configured webhook.
4. The webhook (exposed via ngrok) returns Plivo XML instructions.
5. IVR flow executes.

### Level 1 – Language Selection

- Press `1` for English
- Press `2` for Spanish

### Level 2 – Action Selection

- Press `1` → Play audio file
- Press `2` → Attempt call forwarding to associate

Invalid inputs are handled gracefully by redirecting back to the menu.

> Ngrok is used to expose the local Flask server to Plivo's webhook system during development.

---

## Tech Stack

- Python
- Flask
- Plivo Voice API
- Ngrok
- Environment variables for secure credential management

---

## Project Structure

```
plivo-ivr-demo/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/Saea987/plivo-ivr-demo.git
cd plivo-ivr-demo
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
PLIVO_AUTH_ID=your_auth_id
PLIVO_AUTH_TOKEN=your_auth_token
PLIVO_NUMBER=+1xxxxxxxxxx
ASSOCIATE_NUMBER=+91xxxxxxxxxx
```

Ensure `app.py` loads environment variables properly.

### 5. Start ngrok

```bash
ngrok http 5000
```

Copy the HTTPS URL provided by ngrok and update the following webhook URLs inside `app.py`:

- `/level1`
- `/level2`
- `/dial-status`

### 6. Run the Application

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser and initiate an outbound call.

---

## IVR Flow Details

### Outbound Call

The `/call` endpoint uses:

```python
client.calls.create()
```

This triggers Plivo to call the destination number and fetch XML instructions from the configured webhook.

### Level 1 – Language Selection

Implemented using the `<GetInput>` XML verb to capture DTMF input and route to `/level2`.

### Level 2 – Branching Logic

Based on user input:

| Input | Action |
|-------|--------|
| `1` | Plays an MP3 file using `<Play>` |
| `2` | Uses `<Dial>` to bridge the call to an associate |
| Invalid | Redirects back to Level 1 |

### Dial Status Handling

The `/dial-status` webhook:

- Logs dial status
- Handles failed connections
- Ends call gracefully if connection cannot be completed

---

## Features Implemented

- Outbound call initiation
- Multi-level IVR
- DTMF handling
- Audio playback
- Call bridging using the Dial verb
- Webhook integration
- Invalid input handling
- Graceful failure handling
- Environment variable-based credential management

---

## Known Limitations

- Call forwarding behavior may depend on account-level permissions.
- Telecom routing restrictions may affect international calls.
- Ngrok is used for development; production deployment should use a public cloud server.

---

## Conclusion

This project demonstrates the integration of Plivo Voice APIs with a backend application to build a multi-level IVR system with branching logic, webhook handling, and outbound call management.
