#!/usr/bin/env python3
"""
GoodWords Startup Script
Starts both Flask backend and React frontend
"""

import subprocess
import time
import os
import signal
import sys
from pathlib import Path

def start_backend():
    """Start Flask backend server"""
    print("🚀 Starting Flask backend server...")
    backend_dir = Path(__file__).parent / "backend" / "api"
    
    backend_process = subprocess.Popen([
        sys.executable, "app.py"
    ], cwd=backend_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    return backend_process

def start_frontend():
    """Start React frontend server"""
    print("🌐 Starting React frontend server...")
    frontend_dir = Path(__file__).parent / "frontend"
    
    # Check if node_modules exists, if not install dependencies
    if not (frontend_dir / "node_modules").exists():
        print("📦 Installing React dependencies...")
        subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
    
    frontend_process = subprocess.Popen([
        "npm", "start"
    ], cwd=frontend_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    return frontend_process

def main():
    """Main startup function"""
    print("🕊️  GoodWords: Bible Moral Evolution System")
    print("=" * 50)
    print("Starting full-stack application...")
    print()
    
    processes = []
    
    try:
        # Start backend
        backend_process = start_backend()
        processes.append(backend_process)
        
        # Wait a moment for backend to start
        time.sleep(3)
        
        # Start frontend
        frontend_process = start_frontend()
        processes.append(frontend_process)
        
        print()
        print("✅ Both servers started!")
        print()
        print("🔗 Access URLs:")
        print("   Frontend (React): http://localhost:3000")
        print("   Backend (Flask):  http://localhost:5000")
        print("   API Health:       http://localhost:5000/api/health")
        print()
        print("🎯 Features Available:")
        print("   • Belief Matcher: Search all Bible verses by similarity")
        print("   • Moral Evolution: Visualize moral dimensions across books")
        print("   • Testament Comparison: Compare Old vs New Testament")
        print()
        print("Press Ctrl+C to stop both servers")
        
        # Keep running until interrupted
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            for i, process in enumerate(processes):
                if process.poll() is not None:
                    print(f"⚠️  Process {i} terminated unexpectedly")
                    return
                    
    except KeyboardInterrupt:
        print("\n🛑 Stopping servers...")
        
        for process in processes:
            try:
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
        
        print("✅ All servers stopped")

if __name__ == "__main__":
    main()