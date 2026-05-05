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
@RequestMapping("/users")
public class UsersController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    private final JdbcTemplate jdbcTemplate;
    private final TokenService tokenService;

    public UsersController(LegacyCrudService legacyCrudService,
                           ModuleRegistry moduleRegistry,
                           JdbcTemplate jdbcTemplate,
                           TokenService tokenService) {
        super(moduleRegistry.getRequired("users"), legacyCrudService);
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
                "select * from users where yonghuzhanghao = ? and mima = ? limit 1",
                username,
                password
        );
        if (rows.isEmpty()) {
            return R.error("Invalid username or password");
        }

        Map<String, Object> user = rows.getFirst();
        String token = tokenService.generateToken(((Number) user.get("id")).longValue(), username, "users", "user");
        return R.ok()
                .putValue("token", token)
                .putValue("tableName", "users")
                .putValue("role", "user")
                .putValue("userId", user.get("id"));
    }

    @IgnoreAuth
    @PostMapping("/register")
    public R register(@RequestBody Map<String, Object> payload) {
        Long count = jdbcTemplate.queryForObject(
                "select count(*) from users where yonghuzhanghao = ?",
                Long.class,
                payload.get("yonghuzhanghao")
        );
        if (count != null && count > 0) {
            return R.error("User already exists");
        }
        jdbcTemplate.update("""
                        insert into users(yonghuzhanghao,mima,yonghuxingming,touxiang,xingbie,nianling,lianxidianhua,addtime)
                        values(?,?,?,?,?,?,?,now())
                        """,
                payload.get("yonghuzhanghao"),
                payload.get("mima"),
                payload.get("yonghuxingming"),
                payload.get("touxiang"),
                payload.get("xingbie"),
                payload.get("nianling"),
                payload.get("lianxidianhua"));
        return R.ok();
    }

    @GetMapping("/session")
    public R session(HttpServletRequest request) {
        Long userId = RequestAuthHolder.getRequiredUser(request).userId();
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("select * from users where id = ? limit 1", userId);
        return R.ok().putValue("data", rows.isEmpty() ? null : rows.getFirst());
    }

    @RequestMapping("/resetPass")
    public R resetPass(@RequestParam String username, HttpServletRequest request) {
        if (!RequestAuthHolder.getRequiredUser(request).isAdmin()) {
            return R.error(403, "Only admins can reset passwords");
        }
        int updated = jdbcTemplate.update("update users set mima = '123456' where yonghuzhanghao = ?", username);
        return updated > 0 ? R.ok("Password reset to 123456") : R.error("Account does not exist");
    }

    @RequestMapping("/logout")
    public R logout(HttpServletRequest request) {
        tokenService.invalidateToken(request.getHeader(AuthorizationInterceptor.LOGIN_TOKEN_KEY));
        return R.ok("Logged out");
    }

    @Override
    protected void afterUpdate(Map<String, Object> payload) {
        Object id = payload.get("id");
        Object name = payload.get("yonghuxingming");
        if (id == null || !StringUtils.hasText(String.valueOf(name))) {
            return;
        }
        jdbcTemplate.update(
                "update songs set yonghuxingming = ? where userid = ?",
                String.valueOf(name).trim(),
                toLong(id)
        );
    }

    private String normalizeCredential(String value) {
        return StringUtils.hasText(value) ? value.trim() : value;
    }

    private Long toLong(Object value) {
        if (value instanceof Number number) {
            return number.longValue();
        }
        return Long.parseLong(String.valueOf(value));
    }
}
