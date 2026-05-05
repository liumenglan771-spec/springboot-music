package com.jlwl.springbooton398v4.modules.songs.controller;

import com.jlwl.springbooton398v4.common.auth.AuthUser;
import com.jlwl.springbooton398v4.common.auth.IgnoreAuth;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import com.jlwl.springbooton398v4.common.legacy.R;
import com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.sql.Timestamp;
import java.util.Map;

@RestController
@RequestMapping("/songs")
public class SongsController extends AbstractCrudController {

    private final JdbcTemplate jdbcTemplate;

    public SongsController(LegacyCrudService legacyCrudService, ModuleRegistry moduleRegistry, JdbcTemplate jdbcTemplate) {
        super(moduleRegistry.getRequired("songs"), legacyCrudService);
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    @GetMapping("/info/{id}")
    public R info(@PathVariable Object id, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadRecord(authUser, id)) {
            return forbidden();
        }
        Map<String, Object> row = readRecord(id, authUser);
        increaseClickStats(id, row);
        return R.ok().putValue("data", row);
    }

    @Override
    @IgnoreAuth
    @GetMapping("/detail/{id}")
    public R detail(@PathVariable Object id, HttpServletRequest request) {
        Map<String, Object> row = legacyCrudService().info(moduleConfig().tableName(), id);
        increaseClickStats(id, row);
        return R.ok().putValue("data", row);
    }

    @RequestMapping("/thumbsup/{id}")
    public R thumbsup(@PathVariable Long id, @RequestParam String type) {
        if ("1".equals(type)) {
            jdbcTemplate.update("update songs set thumbsupnum = ifnull(thumbsupnum,0) + 1 where id = ?", id);
        } else {
            jdbcTemplate.update("update songs set crazilynum = ifnull(crazilynum,0) + 1 where id = ?", id);
        }
        return R.ok("鎶曠エ鎴愬姛");
    }

    @IgnoreAuth
    @GetMapping("/autoSort")
    public R autoSort(@RequestParam Map<String, Object> params) {
        params.put("sort", "clicknum");
        params.put("order", "desc");
        return R.ok().putValue("data", legacyCrudService().listPage(moduleConfig(), params));
    }

    private void increaseClickStats(Object id, Map<String, Object> row) {
        if (row == null) {
            return;
        }
        Timestamp clickTime = new Timestamp(System.currentTimeMillis());
        jdbcTemplate.update("update songs set clicknum = ifnull(clicknum,0) + 1, clicktime = ? where id = ?", clickTime, id);
        Long clickNum = jdbcTemplate.queryForObject(
                "select ifnull(clicknum,0) from songs where id = ?",
                Long.class,
                id
        );
        row.put("clicknum", clickNum);
        row.put("clicktime", clickTime);
    }
}
