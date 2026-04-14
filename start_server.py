"""Start server with logging to file"""
import sys
import os
import logging

os.chdir(r"C:\Users\paulo\.accio\accounts\1727450019\agents\DID-F456DA-2B0D4C\project")

log_path = r"C:\Users\paulo\.accio\accounts\1727450019\agents\DID-F456DA-2B0D4C\project\server.log"
logging.basicConfig(
    filename=log_path,
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

try:
    logging.info("Attempting to import app...")
    from zap10shop.api.app import app
    logging.info("App imported successfully")
    
    import uvicorn
    logging.info("Starting uvicorn on port 8005...")
    uvicorn.run(app, host="0.0.0.0", port=8005, log_level="info")
except Exception as e:
    logging.error(f"FAILED: {e}", exc_info=True)
    print(f"Error: {e}", file=sys.stderr)
