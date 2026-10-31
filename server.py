import socket


# Binding to loopback accepts traffic addressed to this machine's local IP path.
# Other machines cannot reach this socket through a LAN address.
HOST = "127.0.0.1"
# The client must send to this same port, which identifies our receiving socket.
PORT = 50000


def main():
    # Create an IPv4 UDP socket. The with block closes it when this block exits.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        # Register the local address and port with the OS before accepting data.
        # UDP needs no listen()/accept() handshake; we can receive directly.
        receiver.bind((HOST, PORT))
        # flush=True makes output visible immediately, even when redirected.
        print(f"Listening for UDP datagrams on {HOST}:{PORT}", flush=True)
        print("Press Ctrl+C to stop.", flush=True)

        try:
            while True:
                # Wait for one datagram, then return its payload and sender address.
                # 65535 is the maximum buffer size for this call, not a size to
                # wait for. It fits any ordinary IPv4 UDP payload without cutting
                # it short. The OS has already removed the UDP and IP headers.
                payload, address = receiver.recvfrom(65535)
                # An empty payload is a valid datagram, not a closed connection.
                # The tuple identifies the sender's IP address and source port.
                peer_host, peer_port = address
                # Iterating over bytes yields integers. :08b formats each as eight
                # binary digits, with leading zeros, so value 1 becomes 00000001.
                bits = " ".join(f"{byte:08b}" for byte in payload)
                print(
                    f"Received {len(payload)} payload byte(s) from {peer_host}:{peer_port}"
                    f" | hex: {payload.hex() or '(empty)'}"
                    f" | bits: {bits or '(empty)'}",
                    flush=True,
                )
        # Ctrl+C interrupts the blocking receive (or the loop) and closes cleanly.
        except KeyboardInterrupt:
            print("\nStopped.")


# Run when launched as a script; importing this file does not start a receiver.
if __name__ == "__main__":
    main()
