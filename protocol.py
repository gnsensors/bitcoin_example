"""
Bitcoin Network Protocol

This module implements the Bitcoin peer-to-peer network protocol.
It handles message serialization, network communication, and protocol handshake.

The Bitcoin protocol uses a simple message format:
- Magic bytes (4 bytes): Network identifier
- Command (12 bytes): Message type
- Payload length (4 bytes): Size of payload
- Checksum (4 bytes): First 4 bytes of double SHA-256 of payload
- Payload (variable): The actual message data
"""

import hashlib
import socket
import struct
import time
from typing import Optional, Tuple


# Network magic bytes identify which Bitcoin network we're connecting to
MAGIC_MAINNET = 0xD9B4BEF9
MAGIC_TESTNET = 0x0709110B  # We'll use testnet for safety
MAGIC_REGTEST = 0xDAB5BFFA

# Protocol version
PROTOCOL_VERSION = 70015

# Service flags
NODE_NETWORK = 1  # Can serve full blocks


class Message:
    """
    Bitcoin protocol message wrapper.

    All Bitcoin network messages follow this structure.
    """

    def __init__(self, command: str, payload: bytes, magic: int = MAGIC_TESTNET):
        self.magic = magic
        self.command = command
        self.payload = payload

    def serialize(self) -> bytes:
        """
        Serialize message to bytes for network transmission.

        Message format:
        - 4 bytes: magic (network ID)
        - 12 bytes: command (ASCII, null-padded)
        - 4 bytes: payload length
        - 4 bytes: checksum
        - variable: payload

        Returns:
            Serialized message ready to send over network
        """
        # Magic bytes (identifies network)
        msg = struct.pack('<I', self.magic)

        # Command name (12 bytes, null-padded)
        command_bytes = self.command.encode('ascii')
        msg += command_bytes + b'\x00' * (12 - len(command_bytes))

        # Payload length
        msg += struct.pack('<I', len(self.payload))

        # Checksum (first 4 bytes of double SHA-256 of payload)
        checksum = hashlib.sha256(hashlib.sha256(self.payload).digest()).digest()[:4]
        msg += checksum

        # Payload
        msg += self.payload

        return msg

    @staticmethod
    def deserialize(data: bytes, magic: int = MAGIC_TESTNET) -> Optional['Message']:
        """
        Deserialize bytes into a Message object.

        Args:
            data: Raw bytes from network
            magic: Expected magic bytes

        Returns:
            Message object or None if invalid
        """
        if len(data) < 24:  # Minimum header size
            return None

        # Parse header
        msg_magic = struct.unpack('<I', data[0:4])[0]
        if msg_magic != magic:
            return None

        command = data[4:16].rstrip(b'\x00').decode('ascii')
        payload_length = struct.unpack('<I', data[16:20])[0]
        checksum = data[20:24]

        if len(data) < 24 + payload_length:
            return None

        payload = data[24:24 + payload_length]

        # Verify checksum
        expected_checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
        if checksum != expected_checksum:
            return None

        return Message(command, payload, msg_magic)


def create_version_message(recv_ip: str, recv_port: int) -> bytes:
    """
    Create a 'version' message for protocol handshake.

    This is the first message sent when connecting to a Bitcoin node.
    It announces our protocol version and capabilities.

    Args:
        recv_ip: IP address of the node we're connecting to
        recv_port: Port of the node we're connecting to

    Returns:
        Serialized version message payload
    """
    payload = b''

    # Protocol version
    payload += struct.pack('<i', PROTOCOL_VERSION)

    # Services we support (NODE_NETWORK)
    payload += struct.pack('<Q', NODE_NETWORK)

    # Timestamp
    payload += struct.pack('<q', int(time.time()))

    # Receiver address services
    payload += struct.pack('<Q', NODE_NETWORK)

    # Receiver address (IPv6 format, IPv4 mapped)
    recv_ip_parts = recv_ip.split('.')
    if len(recv_ip_parts) == 4:
        # IPv4 mapped to IPv6
        payload += b'\x00' * 10 + b'\xff\xff'
        payload += bytes([int(p) for p in recv_ip_parts])
    else:
        payload += b'\x00' * 16

    # Receiver port (big-endian for network addresses)
    payload += struct.pack('>H', recv_port)

    # Sender address services
    payload += struct.pack('<Q', NODE_NETWORK)

    # Sender address (just use zeros for simplicity)
    payload += b'\x00' * 16

    # Sender port
    payload += struct.pack('>H', 0)

    # Nonce (random unique identifier)
    payload += struct.pack('<Q', int(time.time() * 1000000))

    # User agent
    user_agent = b'/PythonMiner:0.1/'
    payload += struct.pack('<B', len(user_agent))
    payload += user_agent

    # Start height (we don't have the blockchain, so 0)
    payload += struct.pack('<i', 0)

    # Relay flag (we don't want transactions relayed to us)
    payload += struct.pack('<?', False)

    return payload


def create_verack_message() -> bytes:
    """
    Create a 'verack' message.

    This acknowledges receipt of a version message.
    After version/verack exchange, the connection is established.

    Returns:
        Empty payload (verack has no data)
    """
    return b''


def create_getdata_message(inv_type: int, inv_hash: bytes) -> bytes:
    """
    Create a 'getdata' message to request specific data.

    Args:
        inv_type: Type of data (1=TX, 2=BLOCK, etc.)
        inv_hash: Hash of the item to request

    Returns:
        Serialized getdata payload
    """
    payload = b''

    # Count of inventory items
    payload += struct.pack('<B', 1)

    # Inventory item
    payload += struct.pack('<I', inv_type)
    payload += inv_hash

    return payload


def create_ping_message(nonce: int) -> bytes:
    """
    Create a 'ping' message.

    Ping keeps the connection alive and measures latency.

    Args:
        nonce: Random value to match with pong response

    Returns:
        8-byte nonce
    """
    return struct.pack('<Q', nonce)


def create_pong_message(nonce: int) -> bytes:
    """
    Create a 'pong' message in response to ping.

    Args:
        nonce: The nonce from the ping message

    Returns:
        8-byte nonce
    """
    return struct.pack('<Q', nonce)


class BitcoinNode:
    """
    Represents a connection to a Bitcoin network node.

    This class handles the low-level network communication and protocol
    implementation for connecting to the Bitcoin testnet.
    """

    def __init__(self, host: str, port: int, testnet: bool = True):
        """
        Initialize Bitcoin node connection.

        Args:
            host: IP address or hostname of Bitcoin node
            port: Port number (18333 for testnet, 8333 for mainnet)
            testnet: Whether to use testnet (True) or mainnet (False)
        """
        self.host = host
        self.port = port
        self.testnet = testnet
        self.magic = MAGIC_TESTNET if testnet else MAGIC_MAINNET
        self.socket: Optional[socket.socket] = None
        self.connected = False

    def connect(self) -> bool:
        """
        Connect to the Bitcoin node and perform handshake.

        The handshake process:
        1. Send version message
        2. Receive version message
        3. Send verack message
        4. Receive verack message

        Returns:
            True if connected successfully
        """
        try:
            # Create TCP socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(30)

            print(f"Connecting to {self.host}:{self.port}...")
            self.socket.connect((self.host, self.port))

            # Send version message
            version_payload = create_version_message(self.host, self.port)
            version_msg = Message('version', version_payload, self.magic)
            self.send_message(version_msg)
            print("Sent version message")

            # Receive version message
            response = self.receive_message()
            if response and response.command == 'version':
                print(f"Received version message from peer")

                # Send verack
                verack_msg = Message('verack', create_verack_message(), self.magic)
                self.send_message(verack_msg)
                print("Sent verack message")

                # Receive verack (and possibly other messages)
                while True:
                    msg = self.receive_message()
                    if msg:
                        print(f"Received {msg.command} message")
                        if msg.command == 'verack':
                            print("Handshake complete!")
                            self.connected = True
                            return True
                        elif msg.command == 'ping':
                            # Respond to ping
                            nonce = struct.unpack('<Q', msg.payload)[0]
                            pong_msg = Message('pong', create_pong_message(nonce), self.magic)
                            self.send_message(pong_msg)
                    else:
                        break

            return False

        except Exception as e:
            print(f"Connection error: {e}")
            return False

    def send_message(self, message: Message):
        """
        Send a message to the Bitcoin node.

        Args:
            message: Message object to send
        """
        if self.socket:
            data = message.serialize()
            self.socket.sendall(data)

    def receive_message(self, timeout: int = 30) -> Optional[Message]:
        """
        Receive a message from the Bitcoin node.

        Args:
            timeout: How long to wait for a message (seconds)

        Returns:
            Message object or None if timeout/error
        """
        if not self.socket:
            return None

        try:
            self.socket.settimeout(timeout)

            # Read message header (24 bytes)
            header = self._receive_bytes(24)
            if not header:
                return None

            # Parse payload length
            payload_length = struct.unpack('<I', header[16:20])[0]

            # Read payload
            payload = self._receive_bytes(payload_length)
            if not payload:
                return None

            # Deserialize complete message
            full_message = header + payload
            return Message.deserialize(full_message, self.magic)

        except socket.timeout:
            return None
        except Exception as e:
            print(f"Receive error: {e}")
            return None

    def _receive_bytes(self, n: int) -> Optional[bytes]:
        """
        Receive exactly n bytes from socket.

        Args:
            n: Number of bytes to receive

        Returns:
            Bytes received or None if connection closed
        """
        data = b''
        while len(data) < n:
            chunk = self.socket.recv(n - len(data))
            if not chunk:
                return None
            data += chunk
        return data

    def disconnect(self):
        """Close the connection to the Bitcoin node."""
        if self.socket:
            self.socket.close()
            self.socket = None
            self.connected = False
            print("Disconnected from node")
