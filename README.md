# PetLedger

A small pet store with a buyer shop and an owner sales assistant.

## Setup

1. Install Ollama from https://ollama.com/download and make sure it is running.
2. Pull the local model:

   ```bash
   ollama pull qwen2.5:3b
   ```

3. Create a virtual environment and install the Python packages:

   ```bash
   python -m venv .venv
   ```

   Activate it:

   ```bash
   .venv\Scripts\activate
   ```

   On macOS or Linux:

   ```bash
   source .venv/bin/activate
   ```

   Install the packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Seed the database with the 100 products. This creates `petledger.db` and is safe to run again without creating duplicates:

   ```bash
   python -m app.seed
   ```

5. Run the app:

   ```bash
   uvicorn app.main:app --reload
   ```

Open http://127.0.0.1:8000 for the shop. The owner assistant is at http://127.0.0.1:8000/owner and is open for the demo with no login. The button on that page clears all purchases after a confirmation step.
