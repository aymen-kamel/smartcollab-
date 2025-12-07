package com.smartcollab.server;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartcollab.common.model.Action;
import org.apache.activemq.ActiveMQConnectionFactory;

import javax.jms.Connection;
import javax.jms.Destination;
import javax.jms.MessageProducer;
import javax.jms.Session;
import javax.jms.TextMessage;
import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Basic TCP server that relays drawing actions to connected clients and
 * publishes them on a JMS topic.
 */
public class TcpServer {

    private final int port = 5000;
    private final Set<ClientHandler> clients = ConcurrentHashMap.newKeySet();
    private final ExecutorService pool = Executors.newFixedThreadPool(50);
    private final ObjectMapper mapper = new ObjectMapper();

    private Connection jmsConnection;
    private Session jmsSession;
    private MessageProducer producer;

    public static void main(String[] args) throws Exception {
        TcpServer server = new TcpServer();
        server.initJms();
        server.start();
    }

    private void initJms() throws Exception {
        ActiveMQConnectionFactory factory = new ActiveMQConnectionFactory("tcp://localhost:61616");
        jmsConnection = factory.createConnection();
        jmsConnection.start();
        jmsSession = jmsConnection.createSession(false, Session.AUTO_ACKNOWLEDGE);
        Destination dest = jmsSession.createTopic("board.actions");
        producer = jmsSession.createProducer(dest);
    }

    public void start() throws IOException {
        ServerSocket serverSocket = new ServerSocket(port);
        System.out.println("TCP server listening on " + port);
        while (true) {
            Socket socket = serverSocket.accept();
            ClientHandler handler = new ClientHandler(socket);
            clients.add(handler);
            pool.submit(handler);
        }
    }

    private void broadcast(String msg) {
        clients.forEach(client -> client.send(msg));
    }

    private class ClientHandler implements Runnable {

        private final Socket socket;
        private final BufferedReader in;
        private final BufferedWriter out;

        ClientHandler(Socket socket) throws IOException {
            this.socket = socket;
            this.in = new BufferedReader(new InputStreamReader(socket.getInputStream()));
            this.out = new BufferedWriter(new OutputStreamWriter(socket.getOutputStream()));
        }

        @Override
        public void run() {
            String line;
            try {
                while ((line = in.readLine()) != null) {
                    Action action = mapper.readValue(line, Action.class);
                    // broadcast serialized action
                    broadcast(line);
                    // publish to JMS
                    TextMessage message = jmsSession.createTextMessage(line);
                    producer.send(message);
                }
            } catch (Exception e) {
                e.printStackTrace();
            } finally {
                try {
                    socket.close();
                } catch (IOException ignored) {
                }
                clients.remove(this);
            }
        }

        public synchronized void send(String msg) {
            try {
                out.write(msg);
                out.write("\n");
                out.flush();
            } catch (IOException e) {
                e.printStackTrace();
            }
        }
    }
}

