package com.jlwl.springbooton398v4.common.auth;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.security.SecureRandom;
import java.time.LocalDateTime;
import java.util.Base64;
import java.util.List;

@Service
public class TokenService {

    private static final SecureRandom SECURE_RANDOM = new SecureRandom();

    private final JdbcTemplate jdbcTemplate;
    private final int expireDays;

    public TokenService(JdbcTemplate jdbcTemplate, @Value("${app.auth.token-expire-days:7}") int expireDays) {
        this.jdbcTemplate = jdbcTemplate;
        this.expireDays = expireDays;
    }

    public String generateToken(Long userId, String username, String tableName, String role) {
        String token = newToken();
        LocalDateTime expireTime = LocalDateTime.now().plusDays(Math.max(1, expireDays));
        jdbcTemplate.update("delete from auth_tokens where userid = ? and tablename = ?", userId, tableName);
        jdbcTemplate.update("""
                insert into auth_tokens (userid, username, tablename, role, token, expiratedtime, addtime)
                values (?, ?, ?, ?, ?, ?, now())
                """, userId, username, tableName, role, token, expireTime);
        return token;
    }

    public void invalidateToken(String token) {
        if (token == null || token.isBlank()) {
            return;
        }
        jdbcTemplate.update("delete from auth_tokens where token = ?", token);
    }

    public AuthUser getByToken(String token) {
        List<AuthUser> users = jdbcTemplate.query("""
                        select userid, username, role, tablename, token
                        from auth_tokens
                        where token = ? and (expiratedtime is null or expiratedtime > now())
                        limit 1
                        """,
                (rs, rowNum) -> map(rs),
                token
        );
        return users.isEmpty() ? null : users.getFirst();
    }

    private String newToken() {
        byte[] randomBytes = new byte[32];
        SECURE_RANDOM.nextBytes(randomBytes);
        return Base64.getUrlEncoder().withoutPadding().encodeToString(randomBytes);
    }

    private AuthUser map(ResultSet rs) throws SQLException {
        return new AuthUser(
                rs.getLong("userid"),
                rs.getString("username"),
                rs.getString("role"),
                rs.getString("tablename"),
                rs.getString("token")
        );
    }
}
