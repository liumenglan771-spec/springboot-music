package com.jlwl.springbooton398v4.modules.banners.controller;

import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import com.jlwl.springbooton398v4.common.legacy.R;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/banners")
public class BannersController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    private final JdbcTemplate jdbcTemplate;

    public BannersController(LegacyCrudService legacyCrudService, ModuleRegistry moduleRegistry, JdbcTemplate jdbcTemplate) {
        super(moduleRegistry.getRequired("banners"), legacyCrudService);
        this.jdbcTemplate = jdbcTemplate;
    }

    @GetMapping("/info")
    public R infoByName(@RequestParam String name) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("select * from banners where name = ? limit 1", name);
        return R.ok().putValue("data", rows.isEmpty() ? null : rows.getFirst());
    }
}
