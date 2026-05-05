package com.jlwl.springbooton398v4.common.auth;

public record AuthUser(Long userId, String username, String role, String tableName, String token) {

    public boolean isAdmin() {
        return "admins".equalsIgnoreCase(tableName) || "admin".equalsIgnoreCase(role);
    }
}
