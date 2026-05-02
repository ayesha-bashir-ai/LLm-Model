# API Documentation for Courage Is Calling Chatbot

## Overview

This API allows you to integrate the Courage Is Calling chatbot with other applications like Jarvis. The chatbot is trained exclusively on Ryan Holiday's book "Courage Is Calling" and will ONLY answer questions related to this book.

## Base URL
http://localhost:8000


## Authentication

No authentication required for local development. For production, add API keys in the configuration.

---

## Endpoints

### 1. Send Message to Chatbot

**Endpoint:** `POST /chat`

**Description:** Send a question about "Courage Is Calling" and get a response based only on the book.

**Request Body:**
```json
{
  "message": "What does Ryan Holiday say about fear?",
  "session_id": "optional-session-id"
}

{
  "response": "According to Ryan Holiday in 'Courage Is Calling', fear is natural but we must act despite it. The book teaches that courage is not the absence of fear, but action in the face of fear.",
  "session_id": "abc12345",
  "book": "Courage Is Calling by Ryan Holiday",
  "timestamp": "2024-01-01T12:00:00"
}

{
  "detail": "Error message here"
}