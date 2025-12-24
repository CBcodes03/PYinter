import uvicorn
import subprocess
import time

if __name__ == "__main__":
    subprocess.Popen(["python3", "autoscaler.py"])
    time.sleep(5) # Give autoscaler some time to start
    uvicorn.run("server:app", host="0.0.0.0", port=5000, reload=True)