# Video transport lab

Build intuition for real-time video and audio over IP, one small experiment at a
time. Eventually, use what we learn to test and debug real video connections.

Start with a single UDP datagram between two processes on the same machine. Add a
capability when an experiment reveals a reason to need it.

## Experiment 1: send one byte

Requires Python 3. No packages, virtual environment, or administrator privileges
are needed to run the programs.

Open two terminals in this directory. In terminal 1, start the receiver:

```sh
python3 server.py
```

In terminal 2, send one byte:

```sh
python3 client.py
```

The server should print something like this; the sender's port will vary:

```text
Listening for UDP datagrams on 127.0.0.1:50000
Press Ctrl+C to stop.
Received 1 payload byte(s) from 127.0.0.1:43210 | hex: 01 | bits: 00000001
```

The byte has numeric value 1. This is not the text character `"1"`, whose ASCII
value is 49 (`00110001` in binary).

Try changing the byte, then removing the payload entirely:

```sh
python3 client.py --byte 0
python3 client.py --byte 255
python3 client.py --empty
python3 client.py
```

The server reports `00000000`, `11111111`, an empty payload, then `00000001`.
An empty datagram is still a message: it does not stop the server. A zero-valued
byte is different from a zero-length payload.

Stop the server with Ctrl+C. If the port is already in use, stop the other copy
or change `PORT` in `config.py` to an unused port.

`config.py` defines `HOST` and `PORT` once. Both scripts import these settings
when they start. After changing them, restart the server and run the client again
so both processes use the updated values.

## What is the smallest thing we can send?

The socket API accepts whole bytes, not individual bits. To represent a single
binary choice, we can use a byte whose value is 0 or 1; seven bits are unused.
The smallest **nonempty payload** is therefore one byte, or eight bits.

UDP also allows a **zero-byte payload**. It still has a UDP header and an IP
header. [RFC 768](https://www.rfc-editor.org/rfc/rfc768.html) defines an eight-byte
UDP header and permits the UDP length to be eight, leaving no payload.

For the IPv4 packets used here, with no IP options:

| Application payload | UDP header | IPv4 header | Total IP packet |
| --- | --- | --- | --- |
| 0 bytes | 8 bytes | 20 bytes | 28 bytes (224 bits) |
| 1 byte | 8 bytes | 20 bytes | 29 bytes (232 bits) |

The IPv4 header size comes from
[RFC 791](https://www.rfc-editor.org/rfc/rfc791.html). These are IP packet sizes,
not physical wire sizes. Ethernet and Wi-Fi add their own overhead. Loopback
stays inside the machine and does not transmit a physical Ethernet or Wi-Fi
frame, although capture tools may display a link-layer representation.

## What the programs do

```text
client.py                    local IP stack                    server.py
sendto(payload, address)  ->  UDP over IPv4, loopback  ->  recvfrom(buffer_size)
OS-selected source port                                  port 50000
```

- `AF_INET` selects IPv4; `SOCK_DGRAM` selects UDP for these sockets.
- `127.0.0.1` is the loopback address: both processes run on this machine.
- The server binds a port so the OS knows which socket should receive the data.
- The client supplies a destination to `sendto`; the OS assigns its source port.
  Its local socket display may show `0.0.0.0` because it is not bound to a
  specific local address. The server shows the actual source address.
- The OS builds and removes the UDP/IP headers. Python only handles the payload
  and socket addresses.
- Each successful `recvfrom` consumes one datagram. Its argument is the maximum
  payload buffer size, not a number of bytes it waits to accumulate. The buffer
  here is large enough for any ordinary IPv4 UDP payload, avoiding truncation.

See Python's [socket documentation](https://docs.python.org/3/library/socket.html)
for the socket operations.

UDP is connectionless: there is no handshake, established session, or automatic
acknowledgment. Here, "client" means sender and "server" means receiver. Delivery,
ordering, and protection against duplicates are not guaranteed by UDP. A
successful send only means the local OS accepted the datagram; the receiver's
output is how we observe delivery in this experiment.

A pipe or Unix-domain socket could connect local processes, but would bypass IP.
UDP is a useful starting point for the networking questions we want to explore.

## Small experiments to try

1. Send `--byte 1`, then `--byte 49`. Compare a numeric value with an ASCII digit.
2. Send `--empty`, then send another byte. Why is receiving an empty message
   different from not receiving any message?
3. Stop the server and run the client. Does local submission tell you whether
   anyone received the byte? Starting the server later does not recover it.
4. Run the client several times. Observe the sender ports. UDP has no session
   handshake even though the OS still keeps local socket state.

Optional, if tcpdump is installed on Linux: start this in a third terminal before
sending a byte. Packet capture may require administrator privileges.

```sh
sudo tcpdump -i lo -nn -vv -K -X 'udp port 50000'
```

Each part of the command has a specific job:

| Part | Meaning |
| --- | --- |
| `sudo` | Runs the command with administrator privileges, which packet capture may require. This is a separate command, not a tcpdump option. |
| `tcpdump` | Captures packets and prints their contents. |
| `-i lo` | Captures on Linux's loopback interface, `lo`, where our `127.0.0.1` traffic travels. |
| `-nn` | Keeps addresses and ports numeric instead of resolving them to hostnames and service names. |
| `-vv` | Prints more detailed packet information, including IP header fields such as TTL and total length. |
| `-K` | Skips tcpdump's checksum verification. The uppercase `K` matters; this does not disable checksum handling in the OS. |
| `-X` | Prints packet bytes in hexadecimal and ASCII, including IP/UDP headers and payload but excluding the link-layer header. |
| `'udp port 50000'` | Captures only UDP packets whose source or destination port is 50000. The quotes keep the filter together as one shell argument. |

If you change `PORT` in `config.py`, update the port in the capture filter too.
Stop the capture with Ctrl+C. See the
[tcpdump manual](https://www.man7.org/linux/man-pages/man1/tcpdump.1.html)
for more options.

Without `-K`, you may see a warning such as
`[bad udp cksum 0xfe1b -> 0x7b1b!]`. This means tcpdump found `0xfe1b` in the
UDP checksum field but calculated `0x7b1b` as the expected complete checksum.
For this loopback experiment, that is usually a capture artifact: Linux can keep
a partial checksum in the packet and track checksum handling separately in
internal metadata. On a physical interface, hardware may finish the checksum
after the capture point; loopback stays inside the kernel instead.
The [Wireshark documentation on checksum offloading](https://wiki.wireshark.org/CaptureSetup/Offloading)
explains why partial checksums can appear invalid in captures.

Receiving the expected payload at the server supports this explanation. `-K`
only suppresses tcpdump's verification; it does not repair packets or prove that
they are intact. Omit it when you want to investigate checksum problems.

Compare UDP payload length with the enclosing IP packet length. A one-byte
payload should show `UDP, length 1` and an IP length of 29. This capture step is
optional; server output is enough to do the first experiment.

## Where this can grow

These are possible next experiments, not features implemented yet:

| Question | Small addition to explore |
| --- | --- |
| How do I know the receiver heard me? | Echo a byte and measure round-trip time. |
| How do I detect missing, duplicate, or reordered messages? | Send a counter as a sequence number. |
| What changes when messages arrive late or unevenly? | Add pacing, timestamps, and controlled delay/loss. |
| How does this work across a physical link? | Use two machines and inspect addressing, routing, and firewalls. |
| What happens when a frame is bigger than one packet? | Send a tiny raw image; explore MTU, fragmentation, and reassembly. |
| When should I display a frame or play an audio sample? | Add media timestamps, deadlines, and a small jitter buffer. |
| How do existing systems handle these problems? | Compare with RTP/RTCP, then explore RTSP session control and WebRTC. |

Transport and encoding are separate questions. Start with synthetic bytes and
tiny raw frames so a codec does not obscure what the network is doing.
