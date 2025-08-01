#!/usr/bin/env python3
"""
Run embeddings generation with comprehensive monitoring and guardrails
"""

import subprocess
import psutil
import time
import os
import signal
import sys
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('embeddings_generation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class EmbeddingsMonitor:
    def __init__(self):
        self.process = None
        self.start_time = None
        self.max_runtime = 3600  # 1 hour maximum
        self.memory_threshold = 85  # Stop if memory exceeds 85%
        self.cpu_threshold = 90  # Stop if CPU usage exceeds 90% for too long
        self.check_interval = 5  # Check every 5 seconds
        self.high_cpu_count = 0
        self.max_high_cpu_count = 12  # Allow high CPU for up to 1 minute
        
    def start_generation(self):
        """Start the embeddings generation process with monitoring"""
        logger.info("Starting embeddings generation with monitoring...")
        
        # Check initial system state
        if not self._check_system_ready():
            logger.error("System not ready for embeddings generation")
            return False
        
        # Start the process
        try:
            # Use the conda environment
            cmd = [
                '/opt/anaconda3/envs/MageEnv/bin/python',
                'safe_embeddings_processor.py'
            ]
            
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1
            )
            
            self.start_time = time.time()
            logger.info(f"Process started with PID: {self.process.pid}")
            
            # Monitor the process
            return self._monitor_process()
            
        except Exception as e:
            logger.error(f"Failed to start process: {e}")
            return False
    
    def _check_system_ready(self):
        """Check if system is ready for processing"""
        memory = psutil.virtual_memory()
        cpu_percent = psutil.cpu_percent(interval=1)
        
        logger.info(f"System check - Memory: {memory.percent}%, CPU: {cpu_percent}%")
        
        if memory.percent > self.memory_threshold:
            logger.error(f"Memory usage too high: {memory.percent}%")
            return False
            
        if cpu_percent > self.cpu_threshold:
            logger.warning(f"CPU usage high: {cpu_percent}%")
            
        # Check disk space
        disk = psutil.disk_usage('/')
        if disk.percent > 95:
            logger.error(f"Disk space too low: {disk.percent}% used")
            return False
            
        return True
    
    def _monitor_process(self):
        """Monitor the running process"""
        try:
            while self.process.poll() is None:  # Process is still running
                # Check runtime
                elapsed = time.time() - self.start_time
                if elapsed > self.max_runtime:
                    logger.warning("Maximum runtime exceeded - stopping process")
                    self._stop_process()
                    return False
                
                # Check system resources
                try:
                    proc = psutil.Process(self.process.pid)
                    proc_memory = proc.memory_percent()
                    proc_cpu = proc.cpu_percent(interval=1)
                    
                    # System-wide checks
                    sys_memory = psutil.virtual_memory().percent
                    sys_cpu = psutil.cpu_percent(interval=1)
                    
                    # Log status
                    logger.info(
                        f"Status - Runtime: {elapsed:.0f}s, "
                        f"Process Memory: {proc_memory:.1f}%, CPU: {proc_cpu:.1f}%, "
                        f"System Memory: {sys_memory:.1f}%, CPU: {sys_cpu:.1f}%"
                    )
                    
                    # Check memory threshold
                    if sys_memory > self.memory_threshold:
                        logger.error(f"System memory critical: {sys_memory}%")
                        self._stop_process()
                        return False
                    
                    # Check CPU threshold
                    if sys_cpu > self.cpu_threshold:
                        self.high_cpu_count += 1
                        if self.high_cpu_count > self.max_high_cpu_count:
                            logger.error("CPU usage too high for too long")
                            self._stop_process()
                            return False
                    else:
                        self.high_cpu_count = 0
                    
                    # Read and log output
                    self._read_output()
                    
                except psutil.NoSuchProcess:
                    # Process might have ended between checks
                    break
                
                time.sleep(self.check_interval)
            
            # Process completed
            exit_code = self.process.returncode
            if exit_code == 0:
                logger.info("Embeddings generation completed successfully!")
                return True
            else:
                logger.error(f"Process exited with code: {exit_code}")
                self._read_output()  # Get any final output
                return False
                
        except KeyboardInterrupt:
            logger.info("Monitoring interrupted by user")
            self._stop_process()
            return False
        except Exception as e:
            logger.error(f"Monitoring error: {e}")
            self._stop_process()
            return False
    
    def _read_output(self):
        """Read and log process output"""
        try:
            # Non-blocking read
            import select
            
            # Check stdout
            if select.select([self.process.stdout], [], [], 0)[0]:
                line = self.process.stdout.readline()
                if line:
                    logger.info(f"Process: {line.strip()}")
            
            # Check stderr
            if select.select([self.process.stderr], [], [], 0)[0]:
                line = self.process.stderr.readline()
                if line:
                    logger.warning(f"Process Error: {line.strip()}")
                    
        except Exception as e:
            logger.error(f"Error reading output: {e}")
    
    def _stop_process(self):
        """Gracefully stop the process"""
        if self.process and self.process.poll() is None:
            logger.info("Sending SIGTERM to process...")
            self.process.terminate()
            
            # Give it time to shut down gracefully
            try:
                self.process.wait(timeout=30)
                logger.info("Process terminated gracefully")
            except subprocess.TimeoutExpired:
                logger.warning("Process didn't terminate - sending SIGKILL")
                self.process.kill()
                self.process.wait()
    
def main():
    """Main execution"""
    logger.info("=" * 60)
    logger.info("Bible Embeddings Generation - Monitored Execution")
    logger.info("=" * 60)
    
    # Create backup of existing embeddings
    embeddings_db = 'embeddings/bible_embeddings.db'
    if os.path.exists(embeddings_db):
        backup_name = f"{embeddings_db}.backup.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        os.rename(embeddings_db, backup_name)
        logger.info(f"Backed up existing embeddings to: {backup_name}")
    
    # Run with monitoring
    monitor = EmbeddingsMonitor()
    success = monitor.start_generation()
    
    if success:
        logger.info("✅ Embeddings generation completed successfully!")
    else:
        logger.error("❌ Embeddings generation failed or was stopped")
        
        # Restore backup if needed
        if os.path.exists(backup_name) and not os.path.exists(embeddings_db):
            os.rename(backup_name, embeddings_db)
            logger.info("Restored backup due to failure")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())