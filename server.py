import socket


HOST = "127.0.0.1"
PORT = 50000


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind((HOST, PORT))
        print(f"Listening for UDP datagrams on {HOST}:{PORT}", flush=True)
        print("Press Ctrl+C to stop.", flush=True)

        try:
            while True:
                payload, address = receiver.recvfrom(65535)
                peer_host, peer_port = address
                bits = " ".join(f"{byte:08b}" for byte in payload)
                print(
                    f"Received {len(payload)} payload byte(s) from {peer_host}:{peer_port}"
                    f" | hex: {payload.hex() or '(empty)'}"
                    f" | bits: {bits or '(empty)'}",
                    flush=True,
                )
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
