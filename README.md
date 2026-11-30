# MindVault

**MindVault** is an AI-powered personal memory assistant designed to store, organize, and retrieve information from natural language conversations.

## Features

- Saving important information from conversations
- AI-powered memory extraction
- Semantic search using vector embeddings
- Memory categorization
- Entity extraction and recognition
- Relationships between memories
- Date-aware memory retrieval
- Memory management through a graphical interface
- REST API built with FastAPI

## Technologies

- Python
- FastAPI
- Gradio
- PostgreSQL
- pgvector
- Ollama
- Qwen 3
- Nomic Embed Text

## Architecture

Gradio frontend communicates with the FastAPI backend. The backend processes messages using locally running AI models through Ollama and stores memories and embeddings in PostgreSQL with pgvector.

## Requirements

- Python 3.10+
- PostgreSQL with pgvector extension
- Ollama
- Git

## Installation

1. Clone the repository:

   ```bash
   git clone YOUR_REPOSITORY_URL
   cd MindVault
   ```

2. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

3. Activate it on Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Create a `.env` file based on `.env.example` and configure your database and Ollama settings.

6. Install the required Ollama models:

   ```bash
   ollama pull qwen3:1.7b
   ollama pull qwen3:4b
   ollama pull nomic-embed-text
   ```

7. Start the backend:

   ```bash
   uvicorn backend.main:app --reload --port 8080
   ```

8. Start the frontend in another terminal:

   ```bash
   python frontend/app.py
   ```

9. Open the application:

   `http://127.0.0.1:7861`

## API Documentation

When the backend is running, Swagger documentation is available at:

`http://127.0.0.1:8080/docs`

## Project Status

This project is under development.