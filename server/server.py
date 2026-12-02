import socket
from common.transfer import receive_file_stream, send_file_stream, send_bytes_stream
import os
import io
from common.config import unpack_request, pack_ack, pack_error, pack_data, ErrorCode, DEFAULT_HOST, DEFAULT_PORT, DEFAULT_PACKET_SIZE, OpCode, ControlMessage, ProtocolError
import json

class Server:
  def __init__(
    self, 
    host_ip: str = DEFAULT_HOST, 
    port: int = DEFAULT_PORT, 
    size: int = DEFAULT_PACKET_SIZE, 
    root_dir: str="server/content"
  ):
    self.host_ip = host_ip
    self.port = port
    self.SIZE = size
    # TODO: to check that the disk path on server doesn't contain ../.. for security
    self.root_dir = os.path.abspath(root_dir)
    self._handlers = {
      (OpCode.POST, True): self._handle_post_file,
      (OpCode.GET, True): self._handle_get_file,
      (OpCode.POST, False): self._handle_post_folder,
      (OpCode.GET, False): self._handle_get_folder,
    }
    
  def _handle_get_file(self, sock: socket.socket, addr, message: ControlMessage):
    #TODO: find a solution if the packets don't reach the client in order not to block it
    #TODO: what happens if the server breaks before sending all the packets
    # TODO: remove packaging here, send to sl_win just file chunks, without headers
    print("Received get")
    file_path = f"server/content/{message.disk_path}/{message.file_name}"
    exists = os.path.isfile(file_path)
    if exists:
      print("It exists")
      sock.sendto(pack_ack(message.seq_num, message.session_id), addr)
      send_file_stream(sock, addr, file_path, message.session_id, packet_size=self.SIZE)
    else:
      raise ProtocolError(ErrorCode.NOT_FOUND, "There is no such file on disk")

  def _handle_post_file(self, sock: socket.socket, addr, message: ControlMessage):
    print("Received post")
    file_path = f"server/content/{message.disk_path}/{message.file_name}"
    exists = os.path.exists(file_path)
    if not exists:
      sock.sendto(pack_ack(message.seq_num, message.session_id), addr)
      receive_file_stream(sock, addr, message.session_id, file_path, self.SIZE)  
    else:
      raise ProtocolError(ErrorCode.ALREADY_EXISTS, "File with identical name already exists on the server")
  
  def _handle_post_folder(self, sock: socket.socket, addr, message: ControlMessage):
    print("Received post folder req")
    folder_path = os.path.join("server/content", message.disk_path.lstrip("/\\"))
    exists = os.path.exists(folder_path)
    if not exists:
      sock.sendto(pack_ack(message.seq_num, message.session_id), addr)
      os.makedirs(folder_path, exist_ok=True)
    else:
      raise ProtocolError(ErrorCode.ALREADY_EXISTS, "Folder with identical name already exists on the server")

  def _handle_get_folder(self, sock: socket.socket, addr, message: ControlMessage):
    print("Received get folder req")
    folder_path = os.path.join("server/content", message.disk_path.lstrip("/\\"))
    exists = os.path.exists(folder_path)
    if exists:
      sock.sendto(pack_ack(message.seq_num, message.session_id), addr)
      with os.scandir(path = folder_path) as entries:
        # print(type(entries[0]))
        items = [
          {
            "name": e.name,
            "is_dir": e.is_dir(),
            "size": 0 if e.is_dir() else e.stat().st_size
          }
          for e in entries
        ]
        payload = json.dumps(items).encode()
        send_bytes_stream(sock, addr, payload, message.session_id, self.SIZE)
    else:
      raise ProtocolError(ErrorCode.NOT_FOUND, "Folder doesn't exist on disk path")
  
  def listen_client(self):
    # TODO: try catch everything, in case the sender doesn't respect the protocol
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server_socket:
      server_socket.bind((self.host_ip, self.port))
      print("Server listening to", self.host_ip, self.port)
      
      while True:
        try:
          data, addr = server_socket.recvfrom(self.SIZE)
        except ConnectionResetError as e:
          print(e)
          continue
        try:
          message: ControlMessage = unpack_request(data)
        except ProtocolError as e:
          print(f"SERVER: Package malformed from {addr}: {e}")
          continue
        
        try:  
          handler = self._handlers.get((message.opcode, message.is_file), None)
          if handler is None:
            raise ProtocolError(ErrorCode.INVALID_PACKET, "Unsuported operation")
          handler(server_socket, addr, message)
        except ProtocolError as e:
          server_socket.sendto(
            pack_error(
              message.seq_num, 
              message.session_id, 
              e.code, 
            ), 
            addr)
          print(f"SERVER: Protocol Error {e.code.name}: {e}")
        except TimeoutError as e:
          print(f"Transfer intrerrupt {e}")
        except OSError as e:
          server_socket.sendto(
            pack_error(message.seq_num, message.session_id, ErrorCode.INTERNAL_ERROR),
            addr,
          )
          print(f"SERVER: OS Error: {e}")
        except Exception as e:
          print(f"Unexpected error {e}")

if __name__ == '__main__':
  server = Server()
  server.listen_client()