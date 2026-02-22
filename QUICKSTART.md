# Quick Start Guide

## Installation Steps

Since your system uses an externally managed Python environment, you need to create a virtual environment first.

### Option 1: Using the setup script (Recommended)

```bash
./run.sh
```

Then update the `.env` file with your API keys and run the script again.

### Option 2: Manual setup

1. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   ```

2. **Activate the virtual environment:**
   ```bash
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Create `.env` file** (if not exists):
   ```bash
   cp .env.example .env
   # Then edit .env and add your API keys
   ```

5. **Run the backend** (in one terminal):
   ```bash
   source venv/bin/activate  # if not already activated
   uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Run the frontend** (in another terminal):
   ```bash
   source venv/bin/activate  # if not already activated
   streamlit run app.py
   ```

## Access the Application

- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Troubleshooting

### "uvicorn: command not found"
- Make sure you've activated the virtual environment: `source venv/bin/activate`
- Make sure dependencies are installed: `pip install -r requirements.txt`

### "Permission denied" errors
- Try using `python3 -m venv venv` instead of `venv`
- Make sure you have write permissions in the project directory

### API errors
- Check that your `.env` file has valid API keys
- Verify the backend is running on port 8000

