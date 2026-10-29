import argparse
import socket


HOST = "127.0.0.1"
PORT = 50000


def main():
    parser = argparse.ArgumentParser(description="Send one UDP datagram over loopback.")
    payload_options = parser.add_mutually_exclusive_group()
    payload_options.add_argument(
        "--byte", type=int, metavar="0-255", help="byte value (default: 1)"
    )
    payload_options.add_argument(
        "--empty", action="store_true", help="send a datagram with no payload"
    )
    arguments = parser.parse_args()
    byte_value = 1 if arguments.byte is None else arguments.byte
    if not 0 <= byte_value <= 255:
        parser.error("--byte must be between 0 and 255")

    payload = b"" if arguments.empty else bytes([byte_value])

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        sent = sender.sendto(payload, (HOST, PORT))
        local_host, local_port = sender.getsockname()

    print(f"Submitted {sent} payload byte(s) to {HOST}:{PORT}")
    print(f"Local socket: {local_host}:{local_port}")
    print(f"Hex: {payload.hex() or '(empty)'}")
    print("This confirms local submission, not delivery. Check the server output.")


if __name__ == "__main__":
    main()
