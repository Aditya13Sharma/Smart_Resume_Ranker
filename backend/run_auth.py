import os
import uvicorn
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

if __name__ == "__main__":
    # Run the FastAPI application with uvicorn
    uvicorn.run(
        "app.main_auth:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
