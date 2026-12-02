from dataclasses import dataclass
from enum import IntEnum, IntFlag, Enum
import struct

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8080
DEFAULT_PACKET_SIZE = 1000
HEADER_FORMAT = "!BIBB"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
INACTIVITY_TIME = 10

class OpCode(IntEnum):
  NO_ACTION = 0  # 000
  POST = 1       # 001
  GET = 2        # 010
  UPDATE = 3     # 011
  DELETE = 4     # 100

class PacketFlags(IntFlag):
  ACK = 1 << 3
  FIN = 1 << 4   
  ERROR = 1 << 5
  DATA = 1 << 6 # data efectiv de transmis
  TARGET_TYPE = 1 << 7  # # 1 = file, 0 = folder

class OptionFlags(IntFlag):
  NONE = 0
  FILE_NAME = 1 << 0
  DISK_PATH = 1 << 1
  NEW_FILE_NAME = 1 << 2
  NEW_FILE_PATH = 1 << 3
  FILE_SIZE = 1 << 4

class ErrorCode(IntEnum): #
  OK = 0
  NOT_FOUND = 1
  ALREADY_EXISTS = 2
  INVALID_PATH = 3
  INVALID_PACKET = 4
  INTERNAL_ERROR = 5
  
# TODO: complete this
ERROR_MESSAGES = {
  ErrorCode.OK: "..",
  ErrorCode.NOT_FOUND: "File not found",
  ErrorCode.ALREADY_EXISTS: "File name invalid. File already exists",
  ErrorCode.INVALID_PATH: "The path given doesn't exist on disk",
  ErrorCode.INVALID_PACKET: "....",
  ErrorCode.INTERNAL_ERROR: "..."
}

class SlidingWindowMode(Enum):
  SENDER = 1
  RECEIVER = 2

class ProtocolError(Exception):
  def __init__(self, code: ErrorCode, message: str = ""):
    super().__init__(message or code.name)
    self.code = code

def get_error_message(error: ErrorCode) -> str:
  return ERROR_MESSAGES.get(error, "Unkown error")

@dataclass
class ControlMessage:
  opcode: OpCode
  seq_num: int
  session_id: int
  is_file: bool = True
  file_name: str = ""
  disk_path: str = ""
  new_file_name: str = ""
  new_file_path: str = ""
  file_size: int = 0
  
def unpack_header(data: bytes) -> tuple[int, int, int, int]:
    if len(data) < HEADER_SIZE:
        raise ProtocolError(ErrorCode.INVALID_PACKET, "Pachet mai scurt decat header-ul")
    return struct.unpack(HEADER_FORMAT, data[:HEADER_SIZE])


def pack_data(seq: int, session_id: int, chunk: bytes, fin: bool = False, is_file: bool = True) -> bytes:
  flags = PacketFlags.DATA
  if is_file:
      flags |= PacketFlags.TARGET_TYPE
  if fin:
      flags |= PacketFlags.FIN
  return struct.pack(HEADER_FORMAT, int(flags), seq, session_id, 0) + chunk


def pack_ack(seq: int, session_id: int) -> bytes:
  return struct.pack(HEADER_FORMAT, int(PacketFlags.ACK), seq, session_id, 0)

def pack_error(seq: int, session_id: int, code: ErrorCode) -> bytes:
  # TODO: method to multiplex the error code for a intuitive message
  flags = PacketFlags.ACK | PacketFlags.ERROR | PacketFlags.DATA # we're sending the error
  return struct.pack(HEADER_FORMAT, int(flags), seq, session_id, 0) + bytearray([int(code)])

def unpack_response(
  data: bytearray
) -> tuple[int, int, int, ErrorCode] :
  try:
    pack_type, seq_num, session_id, _ = unpack_header(data)
    if pack_type & PacketFlags.ERROR:
      if len(data) != HEADER_SIZE + 1:
        return pack_type, seq_num, session_id, ErrorCode.INTERNAL_ERROR
      code  = ErrorCode(data[HEADER_SIZE])
      return pack_type, seq_num, session_id, code
    return pack_type, seq_num, session_id, ErrorCode.OK
  except ValueError:
    return pack_type, seq_num, session_id, ErrorCode.INVALID_PACKET # codul nu exista in error code
  except Exception:
    # TODO: add generic errors
    return -1, -1, -1, ErrorCode.INTERNAL_ERROR

def pack_request(
  msg: ControlMessage, 
  max_size: int = DEFAULT_PACKET_SIZE
) -> bytes:
  pack_type = int(msg.opcode)
  if msg.is_file:
    pack_type |= PacketFlags.TARGET_TYPE
  options = OptionFlags.NONE
  lengths = bytearray()
  payload = bytearray()
  
  opt_fiels = [
    (OptionFlags.FILE_NAME, msg.file_name, "!B"),
    (OptionFlags.DISK_PATH, msg.disk_path, "!H"),
    (OptionFlags.NEW_FILE_NAME, msg.new_file_name, "!B"),
    (OptionFlags.NEW_FILE_PATH, msg.new_file_path, "!H")
  ]
  for flag, value, fmt in opt_fiels:
    if value:
      encoded = value.encode("utf-8")
      options |= flag
      lengths += struct.pack(fmt, len(encoded))
      payload += encoded
  
  if msg.file_size > 0: # We're not using it for the moment
    options |= OptionFlags.FILE_SIZE
    payload += struct.pack("!Q", msg.file_size)
  
  packet = struct.pack(HEADER_FORMAT, int(pack_type), msg.seq_num, msg.session_id, int(options)) + lengths + payload
  
  if len(packet) > max_size:
    raise ProtocolError(ErrorCode.INVALID_PACKET, "Request exceeds allowed maximum allowed size")
  return packet
  
def unpack_request(data: bytes) -> ControlMessage:
  pack_type, seq_num, session_id, options = unpack_header(data)
  rest = data[HEADER_SIZE:]
  
  pos = 0
  def read_bytes(n: int) -> bytes:
    nonlocal pos
    if pos + n > len(rest):
      raise ProtocolError(ErrorCode.INVALID_PACKET, "Incomplete packet")
    chunk = rest[pos:pos+n]
    pos += n
    return chunk 
  
  try:
    opcode = OpCode(pack_type & 0b111)
  except ValueError:
    raise ProtocolError(ErrorCode.INVALID_PACKET, "Unkown Opcode")
  
  lens = dict()
  opt_fiels = [
    (OptionFlags.FILE_NAME, "!B", 1),
    (OptionFlags.DISK_PATH, "!H", 2),
    (OptionFlags.NEW_FILE_NAME, "!B", 1),
    (OptionFlags.NEW_FILE_PATH, "!H", 2)
  ]
  
  for flag, fmt, size in opt_fiels:
    if options & flag:
      lens[flag] = struct.unpack(fmt, read_bytes(size))[0]
  
  values = dict()
  for (flag, _, _) in opt_fiels:
    if flag in lens:
      values[flag] = read_bytes(lens[flag]).decode()
    else:
      values[flag] = ""
  
  file_size = 0
  if options & OptionFlags.FILE_SIZE:
    file_size = struct.unpack("!Q", read_bytes(8))[0]
    
  return ControlMessage(
    opcode=opcode,
    seq_num=seq_num,
    session_id=session_id,
    is_file=bool(pack_type & PacketFlags.TARGET_TYPE),
    file_name=values[OptionFlags.FILE_NAME],
    disk_path=values[OptionFlags.DISK_PATH],
    new_file_name=values[OptionFlags.NEW_FILE_NAME],
    new_file_path=values[OptionFlags.NEW_FILE_PATH],
    file_size=file_size,
  )
