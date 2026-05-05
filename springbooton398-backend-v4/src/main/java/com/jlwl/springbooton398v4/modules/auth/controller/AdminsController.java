package com.jlwl.springbooton398v4.modules.auth.controller;

import com.jlwl.springbooton398v4.common.auth.AuthorizationInterceptor;
import com.jlwl.springbooton398v4.common.auth.IgnoreAuth;
import com.jlwl.springbooton398v4.common.auth.LoginRequest;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.auth.TokenService;
import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import com.jlwl.springbooton398v4.common.legacy.R;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.http.MediaType;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/admins")
public class AdminsController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    private final JdbcTemplate jdbcTemplate;
    private final TokenService tokenService;

    public AdminsController(LegacyCrudService legacyCrudService,
                            ModuleRegistry moduleRegistry,
                            JdbcTemplate jdbcTemplate,
                            TokenService tokenService) {
        super(moduleRegistry.getRequired("admins"), legacyCrudService);
        this.jdbcTemplate = jdbcTemplate;
        this.tokenService = tokenService;
    }

    @IgnoreAuth
    @PostMapping(value = "/login", consumes = MediaType.APPLICATION_JSON_VALUE)
    public R loginJson(@RequestBody LoginRequest loginRequest) {
        return loginWithCredentials(
                loginRequest == null ? null : loginRequest.username(),
                loginRequest == null ? null : loginRequest.password()
        );
    }

    @IgnoreAuth
    @PostMapping(value = "/login", consumes = MediaType.APPLICATION_FORM_URLENCODED_VALUE)
    public R loginForm(@RequestParam(required = false) String username,
                       @RequestParam(required = false) String password) {
        return loginWithCredentials(username, password);
    }

    private R loginWithCredentials(String username, String password) {
        username = normalizeCredential(username);
        password = normalizeCredential(password);
        if (!StringUtils.hasText(username) || !StringUtils.hasText(password)) {
            return R.error(400, "Username and password are required");
        }

        List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                "select * from admins where username = ? and password = ? limit 1",
                username,
                password
        );
        if (rows.isEmpty()) {
            return R.error("Invalid username or password");
        }

        Map<String, Object> user = rows.getFirst();
        String role = String.valueOf(user.getOrDefault("role", "admin"));
        String token = tokenService.generateToken(((Number) user.get("id")).longValue(), username, "admins", role);
        return R.ok()
                .putValue("token", token)
                .putValue("tableName", "admins")
                .putValue("role", role)
                .putValue("userId", user.get("id"));
    }

    @PostMapping("/register")
    public R register(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        if (!RequestAuthHolder.getRequiredUser(request).isAdmin()) {
            return R.error(403, "Only admins can create admin accounts");
        }
        Long count = jdbcTemplate.queryForObject(
                "select count(*) from admins where username = ?",
                Long.class,
                payload.get("username")
        );
        if (count != null && count > 0) {
            return R.error("Admin already exists");
        }
        jdbcTemplate.update(
                "insert into admins(username,password,role,addtime) values(?,?,?,now())",
                payload.get("username"),
                payload.get("password"),
                payload.getOrDefault("role", "admin")
        );
        return R.ok();
    }

    @GetMapping("/session")
    public R session(HttpServletRequest request) {
        Long userId = RequestAuthHolder.getRequiredUser(request).userId();
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("select * from admins where id = ? limit 1", userId);
        return R.ok().putValue("data", rows.isEmpty() ? null : rows.getFirst());
    }

    @RequestMapping("/resetPass")
    public R resetPass(@RequestParam String username, HttpServletRequest request) {
        if (!RequestAuthHolder.getRequiredUser(request).isAdmin()) {
            return R.error(403, "Only admins can reset passwords");
        }
        int updated = jdbcTemplate.update("update admins set password = '123456' where username = ?", username);
        return updated > 0 ? R.ok("Password reset to 123456") : R.error("Account does not exist");
    }

    @GetMapping("/logout")
    public R logout(HttpServletRequest request) {
        tokenService.invalidateToken(request.getHeader(AuthorizationInterceptor.LOGIN_TOKEN_KEY));
        return R.ok("Logged out");
    }

    private String normalizeCredential(String value) {
        return StringUtils.hasText(value) ? value.trim() : value;
    }
}
