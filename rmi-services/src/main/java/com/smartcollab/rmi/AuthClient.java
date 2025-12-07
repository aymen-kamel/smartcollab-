package com.smartcollab.rmi;

import java.rmi.RemoteException;
import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;
import java.util.Scanner;

/**
 * Client RMI pour tester l'authentification
 * Permet de s'inscrire, se connecter et se déconnecter
 */
public class AuthClient {
    
    private static AuthService authService;
    private static String currentSessionToken;
    private static String currentUsername;
    
    public static void main(String[] args) {
        try {
            // Connexion au registry RMI
            Registry registry = LocateRegistry.getRegistry("localhost", 1099);
            authService = (AuthService) registry.lookup("AuthService");
            
            System.out.println("=== SmartCollab Authentication Client ===");
            System.out.println("Connected to RMI AuthService");
            System.out.println();
            
            Scanner scanner = new Scanner(System.in);
            boolean running = true;
            
            while (running) {
                printMenu();
                System.out.print("Choice: ");
                String choice = scanner.nextLine().trim();
                
                switch (choice) {
                    case "1":
                        register(scanner);
                        break;
                    case "2":
                        login(scanner);
                        break;
                    case "3":
                        validateSession();
                        break;
                    case "4":
                        logout();
                        break;
                    case "5":
                        checkStatus();
                        break;
                    case "6":
                        running = false;
                        if (currentSessionToken != null) {
                            logout();
                        }
                        System.out.println("Goodbye!");
                        break;
                    default:
                        System.out.println("Invalid choice. Please try again.");
                }
                System.out.println();
            }
            
            scanner.close();
        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            e.printStackTrace();
        }
    }
    
    private static void printMenu() {
        System.out.println("1. Register");
        System.out.println("2. Login");
        System.out.println("3. Validate Session");
        System.out.println("4. Logout");
        System.out.println("5. Check Status");
        System.out.println("6. Exit");
    }
    
    private static void register(Scanner scanner) {
        try {
            System.out.print("Username: ");
            String username = scanner.nextLine().trim();
            System.out.print("Password: ");
            String password = scanner.nextLine().trim();
            
            boolean success = authService.register(username, password);
            if (success) {
                System.out.println("✓ Registration successful!");
            } else {
                System.out.println("✗ Registration failed. User may already exist.");
            }
        } catch (RemoteException e) {
            System.err.println("Error during registration: " + e.getMessage());
        }
    }
    
    private static void login(Scanner scanner) {
        try {
            if (currentSessionToken != null) {
                System.out.println("You are already logged in. Please logout first.");
                return;
            }
            
            System.out.print("Username: ");
            String username = scanner.nextLine().trim();
            System.out.print("Password: ");
            String password = scanner.nextLine().trim();
            
            String token = authService.login(username, password);
            if (token != null) {
                currentSessionToken = token;
                currentUsername = username;
                System.out.println("✓ Login successful!");
                System.out.println("Session token: " + token.substring(0, 8) + "...");
            } else {
                System.out.println("✗ Login failed. Invalid credentials.");
            }
        } catch (RemoteException e) {
            System.err.println("Error during login: " + e.getMessage());
        }
    }
    
    private static void validateSession() {
        try {
            if (currentSessionToken == null) {
                System.out.println("No active session.");
                return;
            }
            
            String username = authService.validateSession(currentSessionToken);
            if (username != null) {
                System.out.println("✓ Session is valid for user: " + username);
            } else {
                System.out.println("✗ Session is invalid or expired.");
                currentSessionToken = null;
                currentUsername = null;
            }
        } catch (RemoteException e) {
            System.err.println("Error validating session: " + e.getMessage());
        }
    }
    
    private static void logout() {
        try {
            if (currentSessionToken == null) {
                System.out.println("No active session.");
                return;
            }
            
            authService.logout(currentSessionToken);
            System.out.println("✓ Logged out successfully.");
            currentSessionToken = null;
            currentUsername = null;
        } catch (RemoteException e) {
            System.err.println("Error during logout: " + e.getMessage());
        }
    }
    
    private static void checkStatus() {
        System.out.println("Current Status:");
        if (currentSessionToken != null) {
            System.out.println("  Logged in as: " + currentUsername);
            System.out.println("  Session token: " + currentSessionToken.substring(0, 8) + "...");
        } else {
            System.out.println("  Not logged in");
        }
    }
}

