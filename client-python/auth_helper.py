#!/usr/bin/env python3
"""
Helper pour l'authentification RMI (simulation côté Python)
Pour une vraie intégration RMI, utiliser Pyro4 ou un bridge Java
"""

import socket
import json


class AuthHelper:
    """
    Helper pour l'authentification
    Note: Pour une vraie intégration RMI, il faudrait utiliser Pyro4
    ou créer un bridge Java qui expose une API REST/HTTP
    """
    
    def __init__(self):
        self.session_token = None
        self.username = None
        self.authenticated = False
    
    def authenticate(self, username, password):
        """
        Authentifie un utilisateur
        Pour l'instant, simule l'authentification
        Dans une vraie implémentation, appellerait le service RMI via bridge
        """
        # Simulation: accepte les utilisateurs de démo
        demo_users = {
            "admin": "admin123",
            "user1": "password1",
            "user2": "password2"
        }
        
        if username in demo_users and demo_users[username] == password:
            self.session_token = f"token_{username}_{hash(password)}"
            self.username = username
            self.authenticated = True
            print(f"[AUTH] Authenticated as {username}")
            return True
        else:
            print(f"[AUTH] Authentication failed for {username}")
            return False
    
    def is_authenticated(self):
        """Vérifie si l'utilisateur est authentifié"""
        return self.authenticated and self.session_token is not None
    
    def logout(self):
        """Déconnecte l'utilisateur"""
        if self.authenticated:
            print(f"[AUTH] Logged out {self.username}")
        self.session_token = None
        self.username = None
        self.authenticated = False
    
    def get_username(self):
        """Retourne le nom d'utilisateur actuel"""
        return self.username
    
    def get_session_token(self):
        """Retourne le token de session"""
        return self.session_token
    
    def register(self, username, password):
        """
        Enregistre un nouvel utilisateur
        Pour l'instant, simule l'enregistrement
        Dans une vraie implémentation, appellerait le service RMI via bridge
        """
        # Simulation: vérifie si l'utilisateur existe déjà
        demo_users = {
            "admin": "admin123",
            "user1": "password1",
            "user2": "password2"
        }
        
        if username in demo_users:
            print(f"[AUTH] Registration failed: User {username} already exists")
            return False
        
        # En simulation, on accepte tous les nouveaux utilisateurs
        print(f"[AUTH] Registered new user: {username}")
        return True

