package com.smartcollab.cursor;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartcollab.common.model.Cursor;

import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.nio.charset.StandardCharsets;

public class CursorUdpServer {

    private final int port = 6000;
    private DatagramSocket socket;
    private final ObjectMapper mapper = new ObjectMapper();

    public static void main(String[] args) throws Exception {
        new CursorUdpServer().start();
    }

    public void start() throws Exception {
        socket = new DatagramSocket(port);
        byte[] buffer = new byte[1024];
        System.out.println("UDP Cursor server listening on " + port);
        while (true) {
            DatagramPacket packet = new DatagramPacket(buffer, buffer.length);
            socket.receive(packet);
            String json = new String(packet.getData(), 0, packet.getLength(), StandardCharsets.UTF_8);
            Cursor cursor = mapper.readValue(json, Cursor.class);
            System.out.printf("Cursor: %s x=%.3f y=%.3f%n", cursor.user, cursor.x, cursor.y);
        }
    }
}

