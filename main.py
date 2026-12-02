import subprocess
import time
import sys

from common.config import ControlMessage, OpCode, pack_request, unpack_request

def main():
  try:
    server = subprocess.Popen([sys.executable, "-m", "server.server"])    
    time.sleep(0.1)
    client = subprocess.Popen([sys.executable, "-m", "client.client"])
    server.wait()
    client.wait()
  except KeyboardInterrupt:
    print("Run stopped")
    server.terminate()
    client.terminate()

if __name__=='__main__':
  main()