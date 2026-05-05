package com.jlwl.springbooton398v4.modules.common.controller;

import com.jlwl.springbooton398v4.common.auth.AuthUser;
import com.jlwl.springbooton398v4.common.auth.IgnoreAuth;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import com.jlwl.springbooton398v4.common.legacy.R;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

import java.util.Set;

@RestController
public class CommonController {

    private static final Set<String> PUBLIC_OPTION_TABLES = Set.of("categories", "songs");

    private final ModuleRegistry moduleRegistry;
    private final LegacyCrudService legacyCrudService;

    public CommonController(ModuleRegistry moduleRegistry, LegacyCrudService legacyCrudService) {
        this.moduleRegistry = moduleRegistry;
        this.legacyCrudService = legacyCrudService;
    }

    @IgnoreAuth
    @GetMapping("/option/{tableName}/{columnName}")
    public R option(@PathVariable String tableName, @PathVariable String columnName, HttpServletRequest request) {
        if (!moduleRegistry.isAllowedTable(tableName)) {
            return R.error("涓嶆敮鎸佺殑琛? " + tableName);
        }
        if (!PUBLIC_OPTION_TABLES.contains(tableName)) {
            AuthUser authUser = RequestAuthHolder.getCurrentUser(request);
            if (authUser == null) {
                return R.error(401, "璇峰厛鐧诲綍");
            }
            if (!authUser.isAdmin()) {
                return R.error(403, "鏃犳潈鎿嶄綔");
            }
        }
        return R.ok().putValue("data", legacyCrudService.option(tableName, columnName));
    }
}
