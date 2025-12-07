package com.smartcollab.common.model;

public class Cursor {

    public String user;
    public double x;
    public double y; // normalized 0..1

    public Cursor() {
    }

    public Cursor(String user, double x, double y) {
        this.user = user;
        this.x = x;
        this.y = y;
    }
}

