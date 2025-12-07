package com.smartcollab.rmi;

import java.rmi.registry.LocateRegistry;
import java.rmi.registry.Registry;

public class AuthServerLauncher {

    public static void main(String[] args) throws Exception {
        Registry registry;
        try {
            // Try to get existing registry first
            registry = LocateRegistry.getRegistry(1099);
            // Test if registry is accessible
            registry.list();
            System.out.println("Using existing RMI registry on port 1099");
        } catch (Exception e) {
            // If registry doesn't exist or is not accessible, create a new one
            System.out.println("Creating new RMI registry on port 1099");
            registry = LocateRegistry.createRegistry(1099);
        }
        
        AuthServiceImpl impl = new AuthServiceImpl();
        registry.rebind("AuthService", impl);
        System.out.println("RMI AuthService bound");
    }
}

