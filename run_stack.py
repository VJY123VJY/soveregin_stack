import subprocess
import time
import os
import sys

# Define ports
CORE_PORT = 5503
BRIDGE_PORT = 5500
FLOW_PORT = 5502

def start_service(name, script_path, port):
    print(f"Starting {name} on port {port}...")
    env = os.environ.copy()
    # Add root to PYTHONPATH so services can find modules
    env["PYTHONPATH"] = "c:/Users/Admin/Desktop/Sovereign Stack"
    
    process = subprocess.Popen(
        [sys.executable, script_path],
        cwd=os.path.dirname(script_path),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env
    )
    return process

if __name__ == "__main__":
    base_dir = "c:/Users/Admin/Desktop/Sovereign Stack"
    
    services = [
        ("InsightCore", os.path.join(base_dir, "insight-core/main.py"), CORE_PORT),
        ("InsightBridge", os.path.join(base_dir, "insight-bridge/main.py"), BRIDGE_PORT),
        ("InsightFlow", os.path.join(base_dir, "insight-flow/main.py"), FLOW_PORT),
    ]
    
    processes = []
    try:
        for name, path, port in services:
            p = start_service(name, path, port)
            processes.append(p)
            time.sleep(3) # Give it time to start
            # Check if it crashed
            if p.poll() is not None:
                stdout, stderr = p.communicate()
                print(f"ERROR: {name} failed to start!")
                print(f"STDOUT: {stdout}")
                print(f"STDERR: {stderr}")
                sys.exit(1)
            
        print("\nAll services started.")
        # Keep running until interrupted
        while True:
            for i, (name, path, port) in enumerate(services):
                if processes[i].poll() is not None:
                    print(f"CRITICAL: {name} has stopped!")
                    stdout, stderr = processes[i].communicate()
                    print(f"STDERR: {stderr}")
                    sys.exit(1)
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping services...")
        for p in processes:
            p.terminate()
        print("Done.")
