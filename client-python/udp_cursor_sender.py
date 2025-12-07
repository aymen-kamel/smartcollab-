#!/usr/bin/env python3
"""
UDP Cursor Sender - sends cursor positions via UDP
"""

import json
import socket
import time


class UDPCursorSender:
    def __init__(self, user):
        self.user = user
        self.socket = None
        self.address = ("localhost", 6000)
    
    def start(self):
        """Initialize UDP socket"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        except Exception as e:
            print(f"UDP socket error: {e}")
    
    def send(self, normalized_x, normalized_y):
        """Send cursor position as JSON via UDP"""
        try:
            if self.socket:
                cursor = {
                    "user": self.user,
                    "x": normalized_x,
                    "y": normalized_y
                }
                json_str = json.dumps(cursor)
                data = json_str.encode('utf-8')
                self.socket.sendto(data, self.address)
        except Exception as e:
            print(f"UDP send error: {e}")

