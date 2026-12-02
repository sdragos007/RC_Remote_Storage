import socket
import os
import random
from common.config import ProtocolError, ControlMessage, unpack_response, pack_request, OpCode, PacketFlags, ErrorCode, DEFAULT_HOST, DEFAULT_PORT, DEFAULT_PACKET_SIZE, HEADER_SIZE
from common.transfer import send_file_stream, receive_file_stream, receive_bytes_stream
import json

class Client:
  def __init__(
    self, 
    host = DEFAULT_HOST , 
    port = DEFAULT_PORT, 
    SIZE = DEFAULT_PACKET_SIZE
  ):
    self.host_ip = host
    self.port = port
    self.SIZE = SIZE # size and port should be imported from an env file
          
  def _send_control_request(
    self, 
    sock: socket.socket, 
    msg: ControlMessage, 
    timeout: float = 1.0, 
    retries: int = 3
  ):
    try:
      request = pack_request(msg, max_size=self.SIZE)
    except ProtocolError as e:
      print(f"Packet creation with error {e.code}: {e}")
      return False

    sock.settimeout(timeout)
    try:
      for _ in range(retries):
        sock.sendto(request, (self.host_ip, self.port))
        try:
          data, _ = sock.recvfrom(self.SIZE)
        except TimeoutError:
          print(f"Timeout while trying to send the request packet")
          continue
        try:
          (pack_type, seq_num, session_id, error_code) = unpack_response(data)
          if session_id != msg.session_id:
            print("Received session id differs to the expected one")
            continue
          if error_code != ErrorCode.OK:
            print(f"The acknowledge pack for post with error code {error_code}")
            return False
          if pack_type & PacketFlags.ACK:
            return True
        except ProtocolError as e:
          print(f"Packet creation with error {e.code}: {e}")
          return False
      print("Couldn't connect with the server")
      return False
    finally:
      sock.settimeout(None)


  
  def send_file(
    self, 
    file_name: str, 
    disk_path: str, 
    server_file_name: str, 
    server_disk_path: str
  ):
    # TODO: checking that the session_id is unique
    # TODO: treat errors
    # TODO: check if server_disk_path is valid (and is secure like doesn't contain ../)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
      session_id = random.randrange(256) 
      success = self._send_control_request(
        client_socket,
        ControlMessage(
          OpCode.POST,
          0,
          session_id,
          True,
          server_file_name,
          server_disk_path
        ))
      if success: 
        send_file_stream(
          client_socket, 
          (self.host_ip, self.port), 
          os.path.join(disk_path, file_name), 
          session_id, 
          self.SIZE)
        
  def get_file(self, file_name: str, disk_path: str): 
    # TODO: delete tmp folder as fallback before client could be stopped
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
      session_id = random.randrange(256) 
      success = self._send_control_request(
        client_socket,
        ControlMessage(
          OpCode.GET,
          0,
          session_id,
          True,
          file_name,
          disk_path
        ))
      if success: 
        try:
          receive_file_stream(
            client_socket, 
            (self.host_ip, self.port),
            session_id,
            os.path.join("client", "tmp", disk_path.lstrip("/\\"), file_name), 
            self.SIZE)
        except Exception as e:
          print("Unexpected Error", e)
  
  def create_folder(self, folder_name: str):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
      session_id = random.randrange(256) 
      success = self._send_control_request(
        client_socket,
        ControlMessage(
          OpCode.POST,
          1,
          session_id,
          is_file=False,
          disk_path = folder_name
        ))
      if not success:
        print("Folder couldn't be created")
  
  def get_folder(self, folder_name: str):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
      session_id = random.randrange(256) 
      success = self._send_control_request(
        client_socket,
        ControlMessage(
          OpCode.GET,
          1,
          session_id,
          is_file=False,
          disk_path = folder_name
        ))
      print(success)
      if success:
        data = receive_bytes_stream(
          client_socket,
          (self.host_ip, self.port),
          session_id,
          self.SIZE
        )
        
        print(json.loads(data))
        


client = Client()

client.create_folder("testare")
client.send_file("file.txt", "client", "test.txt", "test")
client.get_folder("")
# print("\n\nAM TRIMIS FIISERUL ACUM PRIMESC\n\n\n")
client.get_file("test.txt", "test")

