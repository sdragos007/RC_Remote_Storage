from common.sliding_window import SlidingWindow
from typing import BinaryIO
from . import config
import socket
import time
import os
import io

def send_file_stream(
  sock: socket.socket, 
  addr, 
  file_path: str, 
  session_id: int, 
  packet_size: int = config.DEFAULT_PACKET_SIZE
):
  with open(file_path, "rb") as file:
    send_stream(sock, addr, file, session_id, packet_size)

def send_bytes_stream(
  sock: socket.socket,
  addr,
  payload: bytes,
  session_id: int,
  packet_size: int = config.DEFAULT_PACKET_SIZE,
  is_file: bool = False,
):
  with io.BytesIO(payload) as buffer:
    send_stream(sock, addr, buffer, session_id, packet_size)

def send_stream(
  sock: socket.socket, 
  addr, 
  stream: BinaryIO, # used in order not to load the full file in ram
  session_id: int, 
  packet_size: int = config.DEFAULT_PACKET_SIZE
):
  chunk_size = packet_size - config.HEADER_SIZE
  sw = SlidingWindow(addr[0], addr[1], sock, size = packet_size)
  sw.start(config.SlidingWindowMode.SENDER, session_id)
  try:
    seq = 1
    current = stream.read(chunk_size)
    while True:     
      next = stream.read(chunk_size)
      is_fin = (next == b"")
      packet = config.pack_data(seq, session_id, current, fin=is_fin)
      sw.put_packet(seq, packet, is_fin)
      if is_fin:
        break
      current = next
      seq += 1
    sw.wait()
  finally:
    sw.stop()

def receive_file_stream(
  sock: socket.socket, 
  addr, 
  session_id: int, 
  save_path: str,
  packet_size: int = config.DEFAULT_PACKET_SIZE
):
  # TODO: find a solution if the packets don't reach the server in order not to    block it
  # TODO: treat errors that could appear
  file_content = receive_bytes_stream(sock, addr, session_id, packet_size)
  parent_dir = os.path.dirname(save_path)
  if parent_dir:
    os.makedirs(parent_dir, exist_ok=True)
    
  with open(f"{save_path}", "wb") as file:
    file.write(file_content)
  print(f"Filed saved successfully! {len(file_content)} bytes.")
  
def receive_bytes_stream(
  sock: socket.socket, 
  addr, 
  session_id: int, 
  packet_size: int = config.DEFAULT_PACKET_SIZE 
) -> bytes:
  sw = SlidingWindow(addr[0], addr[1], sock, size=packet_size)
  sw.start(config.SlidingWindowMode.RECEIVER, session_id)
  received_data = dict()
  max_num_seq = -1
  last_received = time.monotonic()
  try:
    while True:
      data = sw.get_packet(timeout=0.1)
      if data == None:
        print("Nothign in queue?")
        now = time.monotonic()
        
        if now - last_received > config.INACTIVITY_TIME:
          raise TimeoutError("Inactivity Error in receiver")
        continue
      (seq_number, packet, fin_pack) = data
      if fin_pack:
        max_num_seq = seq_number
      print(data, seq_number)
      received_data[seq_number] = packet    
      last_received = time.monotonic()  
      
      if max_num_seq != -1 and len(received_data.keys()) == max_num_seq:
        print("Am receptionat toate pachetele")
        break
  finally:
    sw.stop()
    
  return b"".join(received_data[i] for i in range(1, max_num_seq + 1))