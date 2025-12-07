package com.smartcollab.cursor;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartcollab.common.model.Cursor;

import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;

public class UDPCursorSender {

    private DatagramSocket socket;
    private InetAddress address;
    private final int port = 6000;
    private final String user;
    private final ObjectMapper mapper = new ObjectMapper();

    public UDPCursorSender(String user) {
        this.user = user;
    }

    public void start() {
        try {
            socket = new DatagramSocket();
            address = InetAddress.getByName("localhost");
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public void send(double normalizedX, double normalizedY) {
        try {
            Cursor cursor = new Cursor(user, normalizedX, normalizedY);
            byte[] payload = mapper.writeValueAsString(cursor).getBytes(StandardCharsets.UTF_8);
            DatagramPacket packet = new DatagramPacket(payload, payload.length, address, port);
            socket.send(packet);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}

