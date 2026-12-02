import queue
import threading
import socket
import time
import select
import random
from .config import SlidingWindowMode, pack_ack, unpack_header, PacketFlags, HEADER_SIZE, OpCode, ProtocolError

class SlidingWindow:
  def __init__(
    self, 
    sock_ip: str, 
    sock_port: int, 
    sock: socket.socket, 
    window_size:int = 10, 
    size = 1000, 
    timeout = 1
  ):
    self.window_size = window_size
    self.sock_ip = sock_ip
    self.sock_port = sock_port

    self._queue = queue.Queue(maxsize=1000)
    self._stop_event = threading.Event()
    self._worker_thread = None
    self._socket: socket = sock
    self.SIZE = size
    self.timeout = timeout
  
  def start(self, mode: SlidingWindowMode, session_id: int | None = None):        
    if mode == SlidingWindowMode.RECEIVER:
      self._worker_thread = threading.Thread(
          target=self._receiver_loop,
          args=(session_id,),
          daemon=True,
      )    
    else:
      self._worker_thread = threading.Thread(
          target=self._sender_loop,
          args=(session_id,),
          daemon=True,
      )
    self._worker_thread.start() # daemon = True in case the client process ends and to prevent errors in chain

  def _sender_loop(self, session_id):
    window = dict()
    self._socket.setblocking(False)
    try:
      final_packet = False
      while not self._stop_event.is_set():
        while len(window) < self.window_size and final_packet == False:
          res = self.get_packet()
          if res == None:
            break
          (seq_number, packet, fin_pack) = res
          window[seq_number] = (seq_number, packet, time.monotonic(), False) # last field indicates if the packet was sent after adding it
          if fin_pack:
            final_packet = True
            break
        for (seq_num, packet, timer, already_sent) in window.values():
          if not already_sent:
            if random.randint(1, 3) == 1:
              print("Droping this packet ", seq_num)
            else:
              print("Am trimis ", seq_num)
              self._socket.sendto(packet, (self.sock_ip, self.sock_port))
            window[seq_num] = (seq_num, packet, timer, True)
              # print(seq_num)
        
        readable, _, _ = select.select([self._socket], [], [], 0.005)
        if readable:
          while True:
            try:
              # TODO: To be tested if the packet is less than 7 bytes
              (packet, addr) = self._socket.recvfrom(self.SIZE)
              try: 
                (
                  pack_type,
                  seq_num,
                  recv_session_id,
                  options
                ) = unpack_header(packet)
              except ProtocolError: 
                print("RECEIVER: Header is invalid. Skipping packet")
                continue
              if session_id != recv_session_id:
                print("__sender: received packet doesn't have the same session id.. Ignoring packet")
                continue
              if pack_type & PacketFlags.ACK:
                window.pop(seq_num, None)
              else:
                print("Server: The received packet is not an ACK")
            except (BlockingIOError, ConnectionResetError):
              break 
      
        now = time.monotonic()
        for (seq_num, packet, timer, already_sent) in window.values():
          if already_sent and now - timer >= self.timeout: 
            self._socket.sendto(packet, (self.sock_ip, self.sock_port))
            print("Sending packet again", seq_num)
            window[seq_num] = (seq_num, packet, now, already_sent)

        if final_packet == True and len(window) == 0:
          break
    finally:
      self._socket.setblocking(True)
  
  def get_packet(self, timeout = 0): # this timeout serves for client blocking
    try:
      return self._queue.get(timeout=timeout)
    except queue.Empty:
      return None
    
  def stop(self):
    self._stop_event.set()
    if self._worker_thread is not None:
      self._worker_thread.join()

  def wait(self):
    if self._worker_thread is not None:
      self._worker_thread.join()
  
  def _receiver_loop(self, session_id):
    try:
      self._socket.settimeout(0.05)
      while not self._stop_event.is_set():
        try:
          data, addr = self._socket.recvfrom(self.SIZE)
        except (TimeoutError, ConnectionResetError) as e:
          if self._stop_event.is_set():
            break
          continue
        print("packet received ", data)
        fin_pack = False
        try: 
          (
            pack_type,
            seq_num,
            recv_session_id,
            options
          ) = unpack_header(data)
        except ProtocolError: 
          print("RECEIVER: Header is invalid. Skipping packet")
          continue
        if not (
          pack_type & 7 == OpCode.NO_ACTION and 
          pack_type & PacketFlags.DATA ):
            print("Received packet is invalid. Ignoring it")
            continue
          
        if recv_session_id != session_id:
          print("Received packet doesn't have the same session ID. Ignoring it")
          continue
  
        if pack_type & PacketFlags.FIN:
          fin_pack = True
        
        self._queue.put((seq_num, data[HEADER_SIZE:], fin_pack))
        self._socket.sendto(pack_ack(seq_num, session_id), addr)
    finally:
      self._socket.settimeout(None)
    
  def put_packet(self, seq_number, packet, fin_pack):
    self._queue.put((seq_number, packet, fin_pack))