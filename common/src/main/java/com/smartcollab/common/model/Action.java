package com.smartcollab.common.model;

import java.util.List;

public class Action {

    public String type; // DRAW, ERASE, CLEAR
    public String user;
    public List<Point> stroke;
    public String color;
    public int thickness;
    public long timestamp;

    public Action() {
    }
}

