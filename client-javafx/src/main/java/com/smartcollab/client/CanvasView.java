package com.smartcollab.client;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartcollab.common.model.Action;
import com.smartcollab.common.model.Point;
import com.smartcollab.cursor.UDPCursorSender;
// Fixed import statements: use fully qualified names for javafx classes to avoid "cannot be resolved" error
import javafx.application.Platform;
import javafx.geometry.Insets;
import javafx.scene.canvas.Canvas;
import javafx.scene.canvas.GraphicsContext;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.Slider;
import javafx.scene.input.MouseEvent;
import javafx.scene.layout.BorderPane;
import javafx.scene.layout.HBox;
import javafx.scene.layout.VBox;
import javafx.scene.paint.Color;

import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.net.Socket;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;

public class CanvasView {

    private final BorderPane root;
    private final Canvas canvas;
    private final GraphicsContext graphics;
    private final ObjectMapper mapper = new ObjectMapper();
    private Socket tcpSocket;
    private BufferedWriter writer;
    private BufferedReader reader;
    private final String user = "user" + new Random().nextInt(1000);
    private UDPCursorSender cursorSender;
    private List<Point> currentStroke = new ArrayList<>();
    private boolean isDrawing = false;
    private String currentColor = "black";
    private int currentThickness = 2;
    private String drawMode = "draw"; // "draw" or "erase"

    public CanvasView() {
        root = new BorderPane();
        canvas = new Canvas(800, 600);
        graphics = canvas.getGraphicsContext2D();
        graphics.setStroke(Color.BLACK);
        graphics.setLineWidth(2);
        root.setCenter(canvas);

        // Toolbar with options
        BorderPane toolbar = new BorderPane();
        toolbar.setPadding(new Insets(5));
        
        // Left side - Tools
        HBox toolsBox = new HBox(5);
        
        Button clearBtn = new Button("Clear All");
        clearBtn.setOnAction(e -> {
            graphics.clearRect(0, 0, canvas.getWidth(), canvas.getHeight());
            sendClear();
        });
        
        Button drawBtn = new Button("Draw");
        drawBtn.setStyle("-fx-background-color: #4CAF50; -fx-text-fill: white;");
        drawBtn.setOnAction(e -> setDrawMode());
        
        Button eraseBtn = new Button("Eraser");
        eraseBtn.setStyle("-fx-background-color: #f44336; -fx-text-fill: white;");
        eraseBtn.setOnAction(e -> setEraseMode());
        
        toolsBox.getChildren().addAll(clearBtn, drawBtn, eraseBtn);
        
        // Color selection
        HBox colorBox = new HBox(5);
        Label colorLabel = new Label("Color:");
        colorBox.getChildren().add(colorLabel);
        
        String[] colors = {"black", "red", "blue", "green", "yellow", "purple", "orange", "pink"};
        for (String color : colors) {
            Button colorBtn = new Button();
            colorBtn.setPrefSize(25, 25);
            colorBtn.setStyle("-fx-background-color: " + color + ";");
            colorBtn.setOnAction(e -> setColor(color));
            colorBox.getChildren().add(colorBtn);
        }
        
        // Thickness slider
        HBox thicknessBox = new HBox(5);
        Label thicknessLabel = new Label("Thickness:");
        Slider thicknessSlider = new Slider(1, 20, 2);
        thicknessSlider.setPrefWidth(150);
        Label thicknessValue = new Label("2px");
        
        thicknessSlider.valueProperty().addListener((obs, oldVal, newVal) -> {
            currentThickness = newVal.intValue();
            thicknessValue.setText(currentThickness + "px");
        });
        
        thicknessBox.getChildren().addAll(thicknessLabel, thicknessSlider, thicknessValue);
        
        // Combine all tools
        VBox leftTools = new VBox(5);
        leftTools.getChildren().addAll(toolsBox, colorBox, thicknessBox);
        
        toolbar.setLeft(leftTools);
        
        // Status label on right
        Label statusLabel = new Label("User: " + user + " | Not connected");
        toolbar.setRight(statusLabel);
        
        root.setTop(toolbar);

        canvas.addEventHandler(MouseEvent.MOUSE_PRESSED, e -> {
            isDrawing = true;
            currentStroke = new ArrayList<>();
            currentStroke.add(new Point(e.getX(), e.getY()));
            
            if ("erase".equals(drawMode)) {
                graphics.setStroke(Color.WHITE);
                graphics.setLineWidth(currentThickness * 2);
            } else {
                graphics.setStroke(Color.web(currentColor));
                graphics.setLineWidth(currentThickness);
            }
            
            graphics.beginPath();
            graphics.moveTo(e.getX(), e.getY());
            graphics.stroke();
        });
        canvas.addEventHandler(MouseEvent.MOUSE_DRAGGED, e -> {
            if (isDrawing) {
                currentStroke.add(new Point(e.getX(), e.getY()));
                
                if ("erase".equals(drawMode)) {
                    graphics.setStroke(Color.WHITE);
                    graphics.setLineWidth(currentThickness * 2);
                } else {
                    graphics.setStroke(Color.web(currentColor));
                    graphics.setLineWidth(currentThickness);
                }
                
                graphics.lineTo(e.getX(), e.getY());
                graphics.stroke();
                sendCursor(e.getX() / canvas.getWidth(), e.getY() / canvas.getHeight());
            }
        });
        canvas.addEventHandler(MouseEvent.MOUSE_RELEASED, e -> {
            if (isDrawing && !currentStroke.isEmpty()) {
                // Add final point if not already added
                Point lastPoint = currentStroke.get(currentStroke.size() - 1);
                if (lastPoint.x != e.getX() || lastPoint.y != e.getY()) {
                    currentStroke.add(new Point(e.getX(), e.getY()));
                }
                System.out.println("[MOUSE_RELEASE] Sending stroke with " + currentStroke.size() + " points");
                sendDraw(currentStroke);
                isDrawing = false;
                currentStroke.clear();
            }
        });
    }

    public BorderPane getRoot() {
        return root;
    }

    public void startNetworking() {
        try {
            tcpSocket = new Socket("localhost", 5000);
            writer = new BufferedWriter(new OutputStreamWriter(tcpSocket.getOutputStream()));
            reader = new BufferedReader(new InputStreamReader(tcpSocket.getInputStream()));
            new Thread(this::listen).start();
            cursorSender = new UDPCursorSender(user);
            cursorSender.start();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    private void listen() {
        String line;
        try {
            while ((line = reader.readLine()) != null) {
                Action action = mapper.readValue(line, Action.class);
                System.out.println("[RECEIVED] Action: " + action.type + " from user: " + action.user + " (me: " + user + ")");
                
                // Don't draw our own actions (already drawn locally)
                if (user.equals(action.user)) {
                    System.out.println("[SKIP] Ignoring own action from " + user);
                    continue;
                }
                
                if ("CLEAR".equalsIgnoreCase(action.type)) {
                    System.out.println("[CLEAR] Clearing canvas from " + action.user);
                    Platform.runLater(() -> graphics.clearRect(0, 0, canvas.getWidth(), canvas.getHeight()));
                } else if ("DRAW".equalsIgnoreCase(action.type) || "ERASE".equalsIgnoreCase(action.type)) {
                    if (action.stroke != null && !action.stroke.isEmpty()) {
                        // Draw or erase stroke from another user
                        List<Point> stroke = action.stroke;
                        String color = action.color != null ? action.color : "black";
                        int thickness = action.thickness > 0 ? action.thickness : 2;
                        System.out.println("[" + action.type + "] Drawing stroke with " + stroke.size() + " points from " + action.user);
                        Platform.runLater(() -> drawStroke(stroke, color, thickness));
                    } else {
                        System.out.println("[WARNING] " + action.type + " action has no stroke points");
                    }
                } else {
                    System.out.println("[UNKNOWN] Unknown action type: " + action.type);
                }
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    private void sendClear() {
        Action action = new Action();
        action.type = "CLEAR";
        action.user = user;
        action.timestamp = System.currentTimeMillis();
        sendAction(action);
    }

    private void sendDraw(List<Point> stroke) {
        if (stroke == null || stroke.isEmpty()) {
            System.out.println("[WARNING] Trying to send empty stroke");
            return;
        }
        Action action = new Action();
        action.type = "erase".equals(drawMode) ? "ERASE" : "DRAW";
        action.user = user;
        action.stroke = stroke;
        action.color = "erase".equals(drawMode) ? "white" : currentColor;
        action.thickness = "erase".equals(drawMode) ? currentThickness * 2 : currentThickness;
        action.timestamp = System.currentTimeMillis();
        System.out.println("[SEND] Sending " + action.type + " action with " + stroke.size() + " points");
        sendAction(action);
    }
    
    private void setColor(String color) {
        currentColor = color;
        System.out.println("[COLOR] Changed to " + color);
    }
    
    private void setDrawMode() {
        drawMode = "draw";
        System.out.println("[MODE] Switched to Draw mode");
    }
    
    private void setEraseMode() {
        drawMode = "erase";
        System.out.println("[MODE] Switched to Eraser mode");
    }

    private void drawStroke(List<Point> stroke, String colorStr, int thickness) {
        if (stroke == null || stroke.isEmpty()) {
            System.out.println("[WARNING] drawStroke called with empty stroke");
            return;
        }
        
        try {
            Color color = Color.web(colorStr);
            graphics.setStroke(color);
            graphics.setLineWidth(thickness);
            
            // Draw first point as a small circle
            Point first = stroke.get(0);
            graphics.fillOval(first.x - 2, first.y - 2, 4, 4);
            
            // Draw lines between points
            if (stroke.size() > 1) {
                graphics.beginPath();
                graphics.moveTo(first.x, first.y);
                for (int i = 1; i < stroke.size(); i++) {
                    Point curr = stroke.get(i);
                    graphics.lineTo(curr.x, curr.y);
                }
                graphics.stroke();
            }
            
            System.out.println("[DRAW_STROKE] Successfully drew stroke with " + stroke.size() + " points");
        } catch (Exception e) {
            System.out.println("[ERROR] Error drawing stroke: " + e.getMessage());
            e.printStackTrace();
        } finally {
            // Reset to default
            graphics.setStroke(Color.BLACK);
            graphics.setLineWidth(2);
        }
    }

    private void sendAction(Action action) {
        try {
            if (writer == null) {
                return;
            }
            String payload = mapper.writeValueAsString(action);
            writer.write(payload);
            writer.write("\n");
            writer.flush();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    private void sendCursor(double normalizedX, double normalizedY) {
        if (cursorSender != null) {
            cursorSender.send(normalizedX, normalizedY);
        }
    }
}

