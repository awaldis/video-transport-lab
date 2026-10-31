import argparse
import socket


# The loopback address sends traffic through this machine's IP stack, staying local.
HOST = "127.0.0.1"
# The destination port must match the port that server.py binds to.
PORT = 50000


def main():
    parser = argparse.ArgumentParser(description="Send one UDP datagram over loopback.")
    # Choose either a byte value or an empty payload; the two options cannot mix.
    payload_options = parser.add_mutually_exclusive_group()
    payload_options.add_argument(
        "--byte", type=int, metavar="0-255", help="byte value (default: 1)"
    )
    payload_options.add_argument(
        "--empty", action="store_true", help="send a datagram with no payload"
    )
    arguments = parser.parse_args()
    # With no --byte option, send the numeric value 1. One byte holds 0 through 255.
    byte_value = 1 if arguments.byte is None else arguments.byte
    if not 0 <= byte_value <= 255:
        parser.error("--byte must be between 0 and 255")

    # bytes([1]) is one byte with bits 00000001, not the text character "1".
    # b"" contains zero bytes, but sending it still creates a UDP datagram.
    payload = b"" if arguments.empty else bytes([byte_value])

    # AF_INET selects IPv4; SOCK_DGRAM selects UDP here. No handshake is needed.
    # The with block closes the socket when we leave it, including on an error.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        # One call submits one datagram. The OS supplies its UDP and IP headers.
        # The return value counts payload bytes, not headers, and does not prove
        # delivery. Sending an empty datagram successfully returns zero.
        sent = sender.sendto(payload, (HOST, PORT))
        # We did not bind a source port, so the OS chose one automatically.
        # The local address may still show 0.0.0.0 for this unconnected socket;
        # the server will see the actual source address, 127.0.0.1.
        local_host, local_port = sender.getsockname()

    print(f"Submitted {sent} payload byte(s) to {HOST}:{PORT}")
    print(f"Local socket: {local_host}:{local_port}")
    # Hexadecimal displays each payload byte as two digits: value 1 becomes "01".
    print(f"Hex: {payload.hex() or '(empty)'}")
    print("This confirms local submission, not delivery. Check the server output.")


# Run when launched as a script; importing this file does not send anything.
if __name__ == "__main__":
    main()
