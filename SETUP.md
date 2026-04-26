# Setup Guide — Google Drive ADK Agent

## Overview

A conversational AI agent built with Google Agent Development Kit (ADK) that can
list, search, and retrieve metadata for files in Google Drive. The agent uses
Gemini 2.0 Flash via the Google AI API and calls the Drive REST API directly
using a user OAuth token.

---

## Project Structure

```
rajib_mcp/
├── sample/
│   ├── __init__.py        # Package init
│   └── agent.py           # Agent definition + Drive tools
├── .env                   # Runtime environment variables (never commit)
├── client_secrets.json    # OAuth 2.0 client credentials (never commit)
├── drive_token.json       # Drive OAuth tokens (never commit)
├── get_drive_token.py     # One-time script to obtain Drive OAuth tokens
├── requirements.txt       # Python dependencies
└── SETUP.md               # This file
```

---

## Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.12+ |
| pip | any recent |
| gcloud CLI | any recent (for ADC auth) |

---

## Step 1 — Google Cloud Project

Use project: **`gen-lang-client-0172427287`**

This is a Google AI Studio project. It uses the **Google AI API** (not Vertex AI)
for model inference.

### APIs to enable

Enable both APIs on the project:

```bash
gcloud services enable aiplatform.googleapis.com --project gen-lang-client-0172427287
gcloud services enable drive.googleapis.com --project gen-lang-client-0172427287
```

---

## Step 2 — Application Default Credentials (ADC)

ADC is used for Google Cloud service calls (e.g. resolving the project ID).

```bash
gcloud auth application-default login --account=rajib76.gcp@gmail.com
gcloud auth application-default set-quota-project gen-lang-client-0172427287
```

---

## Step 3 — Google AI API Key

The agent model (Gemini 2.0 Flash) uses the Google AI API, not Vertex AI.
Obtain an API key from:

> https://aistudio.google.com/apikey

Store it in `.env` (see Step 5).

---

## Step 4 — OAuth 2.0 Client for Drive Access

The Drive tools call the Google Drive REST API on behalf of the user.
This requires a user OAuth token obtained through an OAuth 2.0 Desktop client.

### 4a. Create an OAuth 2.0 Client

1. Go to **Google Cloud Console → APIs & Services → Credentials**
   - Project: `gen-lang-client-0172427287`
2. Click **"+ CREATE CREDENTIALS"** → **"OAuth 2.0 Client ID"**
3. Application type: **Desktop app**
4. Download the JSON file and save it as **`client_secrets.json`** in the project root

### 4b. Configure OAuth Consent Screen

1. Go to **APIs & Services → OAuth consent screen**
2. Click the **"Audience"** tab
3. Under **"Test users"**, click **"+ ADD USERS"**
4. Add: `rajib76.gcp@gmail.com`
5. Save

### 4c. Obtain the Drive Token

Run once to authenticate and save the Drive OAuth tokens:

```bash
.venv/bin/python get_drive_token.py
```

A browser window opens. Sign in as `rajib76.gcp@gmail.com` and grant Drive access.
The token is saved to **`drive_token.json`**.

Token structure saved:

```json
{
  "access_token": "ya29.xxx",
  "refresh_token": "1//xxx",
  "token_uri": "https://oauth2.googleapis.com/token",
  "client_id": "511354492757-xxx.apps.googleusercontent.com",
  "client_secret": "GOCSPX-xxx",
  "scopes": ["https://www.googleapis.com/auth/drive"]
}
```

> The agent auto-refreshes the access token on every tool call using the
> refresh token. You do not need to re-run `get_drive_token.py` unless the
> refresh token is revoked.

---

## Step 5 — Environment Variables (.env)

Create a `.env` file in the project root:

```
GOOGLE_CLOUD_PROJECT=gen-lang-client-0172427287
GOOGLE_CLOUD_LOCATION=global
GOOGLE_API_KEY=AIza...your-key-here
```

| Variable | Required | Description |
|---|---|---|
| `GOOGLE_CLOUD_PROJECT` | Yes | GCP project ID |
| `GOOGLE_CLOUD_LOCATION` | Yes | Agent Registry location (`global`) |
| `GOOGLE_API_KEY` | Yes | Google AI API key for Gemini model calls |

---

## Step 6 — Python Environment

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### requirements.txt

```
google-adk>=1.31.1
a2a-sdk>=0.3.4,<0.4.0
google-cloud-iamconnectorcredentials>=0.1.0
python-dotenv>=1.0.0
```

> **Important:** `a2a-sdk` must be pinned to `<0.4.0`. Version 1.x has breaking
> API changes that break `google-adk`'s Agent Registry imports.

---

## Step 7 — Run the Agent

```bash
.venv/bin/adk web . --port=8080
```

Open **http://localhost:8080** in your browser, select the **sample** agent,
and start chatting.

---

## Available Tools

| Tool | Description | Example prompt |
|---|---|---|
| `list_recent_files` | Lists most recently modified Drive files | "list my recent files" |
| `search_files` | Searches Drive by name or content | "find files about budget" |
| `get_file_metadata` | Returns metadata for a file by ID | "get details for file ID 1abc..." |

---

## Credential Files (Never Commit)

Add these to `.gitignore`:

```
.env
client_secrets.json
drive_token.json
```

---

## Troubleshooting

| Error | Cause | Fix |
|---|---|---|
| `404 NOT_FOUND` for Gemini model | Wrong model location or Vertex AI enabled | Ensure `GOOGLE_GENAI_USE_VERTEXAI=False` and `GOOGLE_API_KEY` is set |
| `429 RESOURCE_EXHAUSTED` | Free-tier rate limit | Wait 60 seconds and retry |
| `403 Forbidden` on Drive API | Token expired or missing | Re-run `get_drive_token.py` |
| `JSONDecodeError` on `drive_token.json` | Stray characters in file | Re-run `get_drive_token.py` to regenerate |
| `a2a` import error | Wrong `a2a-sdk` version | Run `pip install "a2a-sdk>=0.3.4,<0.4.0"` |
| Port already in use | Another process on the port | Use a different port: `--port=8081` |
| `ModuleNotFoundError: google.cloud.iamconnectorcredentials_v1alpha` | Missing dependency | Run `pip install google-cloud-iamconnectorcredentials` |

---

## Architecture Notes

- **Model**: Gemini 2.0 Flash via Google AI API (`GOOGLE_GENAI_USE_VERTEXAI=False`)
- **Drive access**: Direct Google Drive REST API v3 calls with user OAuth token
- **Token refresh**: Automatic on every tool call using the stored refresh token
- **Session storage**: Local SQLite (`.adk/session.db`) managed by ADK web server
- **`gen-lang-client-*` projects**: These are Google AI Studio projects. They do not
  support Vertex AI model inference endpoints — use the Google AI API key instead.
