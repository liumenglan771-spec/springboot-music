package com.jlwl.springbooton398v4.modules.common.controller;

import com.jlwl.springbooton398v4.common.auth.AuthUser;
import com.jlwl.springbooton398v4.common.auth.IgnoreAuth;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleConfig;
import com.jlwl.springbooton398v4.common.legacy.R;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.Map;
import java.util.Set;

public abstract class AbstractCrudController {

    private static final Set<String> PUBLIC_READ_TABLES = Set.of(
            "banners",
            "articles",
            "categories",
            "songs"
    );
    private static final Set<String> SELF_MANAGED_TABLES = Set.of("admins", "users");

    private final ModuleConfig moduleConfig;
    private final LegacyCrudService legacyCrudService;

    protected AbstractCrudController(ModuleConfig moduleConfig, LegacyCrudService legacyCrudService) {
        this.moduleConfig = moduleConfig;
        this.legacyCrudService = legacyCrudService;
    }

    protected ModuleConfig moduleConfig() {
        return moduleConfig;
    }

    protected LegacyCrudService legacyCrudService() {
        return legacyCrudService;
    }

    @GetMapping("/page")
    public R page(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadCollection(authUser)) {
            return forbidden();
        }
        return R.ok().putValue("data", legacyCrudService.page(moduleConfig, params, authUser));
    }

    @IgnoreAuth
    @GetMapping("/list")
    public R list(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getCurrentUser(request);
        if (allowsPublicRead()) {
            return R.ok().putValue("data", legacyCrudService.listPage(moduleConfig, params));
        }
        if (authUser == null) {
            return unauthorized();
        }
        if (!canReadCollection(authUser)) {
            return forbidden();
        }
        return R.ok().putValue("data", legacyCrudService.listPage(moduleConfig, params, authUser));
    }

    @IgnoreAuth
    @GetMapping("/lists")
    public R lists(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getCurrentUser(request);
        if (allowsPublicRead()) {
            return R.ok().putValue("data", legacyCrudService.lists(moduleConfig.tableName(), params));
        }
        if (authUser == null) {
            return unauthorized();
        }
        if (!canReadCollection(authUser)) {
            return forbidden();
        }
        return R.ok().putValue("data", legacyCrudService.lists(moduleConfig, params, authUser));
    }

    @IgnoreAuth
    @GetMapping("/query")
    public R query(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getCurrentUser(request);
        if (allowsPublicRead()) {
            return R.ok("鏌ヨ鎴愬姛").putValue("data", legacyCrudService.queryOne(moduleConfig.tableName(), params));
        }
        if (authUser == null) {
            return unauthorized();
        }
        if (!canReadCollection(authUser)) {
            return forbidden();
        }
        return R.ok("鏌ヨ鎴愬姛").putValue("data", legacyCrudService.queryOne(moduleConfig, params, authUser));
    }

    @GetMapping("/info/{id}")
    public R info(@PathVariable Object id, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadRecord(authUser, id)) {
            return forbidden();
        }
        return R.ok().putValue("data", readRecord(id, authUser));
    }

    @IgnoreAuth
    @GetMapping("/detail/{id}")
    public R detail(@PathVariable Object id, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getCurrentUser(request);
        if (allowsPublicRead()) {
            return R.ok().putValue("data", legacyCrudService.info(moduleConfig.tableName(), id));
        }
        if (authUser == null) {
            return unauthorized();
        }
        if (!canReadRecord(authUser, id)) {
            return forbidden();
        }
        return R.ok().putValue("data", readRecord(id, authUser));
    }

    @PostMapping("/save")
    public R save(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canCreate(authUser)) {
            return forbidden();
        }
        legacyCrudService.save(moduleConfig, payload, authUser);
        return R.ok();
    }

    @PostMapping("/add")
    public R add(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canCreate(authUser)) {
            return forbidden();
        }
        legacyCrudService.save(moduleConfig, payload, authUser);
        return R.ok();
    }

    @PostMapping("/update")
    public R update(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canMutateRecord(authUser, payload.get("id"))) {
            return forbidden();
        }
        int updated = legacyCrudService.update(moduleConfig, payload, authUser);
        if (updated <= 0) {
            return R.error(404, "璁板綍涓嶅瓨鍦ㄦ垨鏃犳潈鎿嶄綔");
        }
        afterUpdate(payload);
        return R.ok();
    }

    @PostMapping("/delete")
    public R delete(@RequestBody java.util.List<Object> ids, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canDelete(authUser)) {
            return forbidden();
        }
        int deleted = legacyCrudService.delete(moduleConfig, ids, authUser);
        if (deleted <= 0) {
            return R.error(404, "璁板綍涓嶅瓨鍦ㄦ垨鏃犳潈鎿嶄綔");
        }
        return R.ok();
    }

    protected void afterUpdate(Map<String, Object> payload) {
        // default no-op
    }

    @GetMapping("/remind/{columnName}/{type}")
    public R remind(@PathVariable String columnName,
                    @PathVariable String type,
                    @RequestParam Map<String, Object> params,
                    HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        long count = legacyCrudService.remindCount(moduleConfig, columnName, type, params, authUser);
        return R.ok().putValue("count", count);
    }

    protected boolean allowsPublicRead() {
        return PUBLIC_READ_TABLES.contains(moduleConfig.tableName());
    }

    protected boolean canReadCollection(AuthUser authUser) {
        return authUser != null && (authUser.isAdmin() || moduleConfig.userScoped());
    }

    protected boolean canReadRecord(AuthUser authUser, Object id) {
        if (authUser == null) {
            return false;
        }
        return authUser.isAdmin()
                || moduleConfig.userScoped()
                || isSelfManagedRecord(authUser, id);
    }

    protected boolean canCreate(AuthUser authUser) {
        return authUser != null && (authUser.isAdmin() || moduleConfig.userScoped());
    }

    protected boolean canMutateRecord(AuthUser authUser, Object id) {
        if (authUser == null) {
            return false;
        }
        return authUser.isAdmin()
                || moduleConfig.userScoped()
                || isSelfManagedRecord(authUser, id);
    }

    protected boolean canDelete(AuthUser authUser) {
        return authUser != null && (authUser.isAdmin() || moduleConfig.userScoped());
    }

    protected Map<String, Object> readRecord(Object id, AuthUser authUser) {
        if (moduleConfig.userScoped() && authUser != null && !authUser.isAdmin()) {
            return legacyCrudService.info(moduleConfig, id, authUser);
        }
        return legacyCrudService.info(moduleConfig.tableName(), id);
    }

    protected R unauthorized() {
        return R.error(401, "璇峰厛鐧诲綍");
    }

    protected R forbidden() {
        return R.error(403, "鏃犳潈鎿嶄綔");
    }

    private boolean isSelfManagedRecord(AuthUser authUser, Object id) {
        Long recordId = toLong(id);
        return SELF_MANAGED_TABLES.contains(moduleConfig.tableName())
                && moduleConfig.tableName().equalsIgnoreCase(authUser.tableName())
                && recordId > 0
                && recordId.equals(authUser.userId());
    }

    private Long toLong(Object value) {
        if (value instanceof Number number) {
            return number.longValue();
        }
        if (value == null || !String.valueOf(value).trim().matches("\\d+")) {
            return 0L;
        }
        return Long.parseLong(String.valueOf(value).trim());
    }
}
