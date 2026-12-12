"""Measures the WiFi round trip between this PC and the phone (or Mac).

How it works: the receiver normally sends a PING packet to the phone about
10 times a second, and the phone sends the same bytes straight back as a PONG.
This script does the same thing on its own and records how long each PONG
took to come back.

Run it INSTEAD of the receiver (close the receiver first, since both need
UDP port 5005):

    python tools/latency_test.py
    python tools/latency_test.py --seconds 120

Then on the phone: type this PC's IP, tap Start sending. The script waits for
the phone's first packet, pings it for --seconds, and prints the results.

The number is the ROUND TRIP (PC -> phone -> PC). One-way delay from the
phone to the PC is roughly half of it.
"""

import argparse
import os
import socket
import statistics
import sys
import time

# Let this script import app_common/protocol from the folder above.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import app_common  # noqa: E402
import protocol  # noqa: E402


def summarise(times_ms, sent, received):
    """Turns a list of round trips (in ms) into the numbers worth reporting."""
    if not times_ms:
        return None
    ordered = sorted(times_ms)
    return {
        "sent": sent,
        "received": received,
        "lost_percent": 100.0 * (sent - received) / sent if sent else 0.0,
        "average": statistics.mean(ordered),
        "median": statistics.median(ordered),
        # 95% of pings came back faster than this.
        "p95": ordered[min(len(ordered) - 1, int(0.95 * len(ordered)))],
        "worst": ordered[-1],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seconds", type=float, default=60.0, help="how long to measure")
    parser.add_argument("--rate", type=float, default=10.0, help="pings per second")
    parser.add_argument("--port", type=int, default=protocol.DEFAULT_PORT)
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind(("", args.port))
    except OSError:
        sys.exit(f"Port {args.port} is busy. Close the TiltWheel receiver and try again.")
    sock.settimeout(0.01)

    # The phone only shows PCs that broadcast a beacon, so send one too.
    beacon = app_common.BeaconSender(args.port)

    print(f"This PC: {app_common.local_ip()}  (UDP {args.port})")
    print("Waiting for the phone... tap Start sending on it.")

    # Step 1: wait for any control packet so we know the phone's address.
    phone = None
    while phone is None:
        beacon.tick()
        try:
            data, addr = sock.recvfrom(2048)
        except socket.timeout:
            continue
        if protocol.unpack(data) is not None:
            phone = addr
    print(f"Phone found at {phone[0]}. Measuring for {args.seconds:.0f} s...")

    # Step 2: ping it on a fixed schedule and time every PONG that comes back.
    times_ms = []
    sent = 0
    end = time.monotonic() + args.seconds
    next_ping = time.monotonic()
    next_print = time.monotonic() + 5.0
    while time.monotonic() < end:
        now = time.monotonic()
        if now >= next_ping:
            # The PING carries the time it was sent; the PONG brings it back.
            sock.sendto(app_common.pack_ping(now), phone)
            sent += 1
            next_ping = now + 1.0 / args.rate
        try:
            data, _ = sock.recvfrom(2048)
        except socket.timeout:
            data = None
        if data:
            sent_at = app_common.unpack_pong(data)
            if sent_at is not None:
                times_ms.append((time.monotonic() - sent_at) * 1000.0)
        if now >= next_print and times_ms:
            print(f"  {len(times_ms)} replies so far, latest {times_ms[-1]:.1f} ms")
            next_print = now + 5.0

    beacon.close()
    sock.close()

    # A few late PONGs can still be in flight, so count what arrived.
    result = summarise(times_ms, sent, len(times_ms))
    if result is None:
        sys.exit("No PONG replies came back. Is the phone app up to date, and on the same WiFi?")

    print()
    print("Round trip, PC -> phone -> PC")
    print(f"  pings sent     {result['sent']}")
    print(f"  replies        {result['received']}  ({result['lost_percent']:.1f}% lost)")
    print(f"  average        {result['average']:.1f} ms")
    print(f"  median         {result['median']:.1f} ms")
    print(f"  95% under      {result['p95']:.1f} ms")
    print(f"  worst          {result['worst']:.1f} ms")
    print(f"One-way delay is roughly half: about {result['median'] / 2:.1f} ms median.")


if __name__ == "__main__":
    main()
