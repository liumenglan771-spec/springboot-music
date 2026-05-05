package com.jlwl.springbooton398v4.modules.system.controller;

import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import com.jlwl.springbooton398v4.common.legacy.R;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/migration")
public class MigrationController {

    private final ModuleRegistry moduleRegistry;

    public MigrationController(ModuleRegistry moduleRegistry) {
        this.moduleRegistry = moduleRegistry;
    }

    @GetMapping("/modules")
    public R modules() {
        return R.ok().putValue("data", Map.of(
                "frontend", "admin-vue3",
                "modules", moduleRegistry.moduleNames()
        ));
    }
}

