package com.jlwl.springbooton398v4.common.db;

import org.springframework.stereotype.Component;

import java.util.List;
import java.util.Map;
import java.util.Set;

@Component
public class ModuleRegistry {

    private final Map<String, ModuleConfig> modules = Map.ofEntries(
            Map.entry("admins", new ModuleConfig("admins", "admins", false)),
            Map.entry("articles", new ModuleConfig("articles", "articles", false)),
            Map.entry("banners", new ModuleConfig("banners", "banners", false)),
            Map.entry("categories", new ModuleConfig("categories", "categories", false)),
            Map.entry("comments", new ModuleConfig("comments", "comments", false)),
            Map.entry("interactions", new ModuleConfig("interactions", "interactions", true)),
            Map.entry("reports", new ModuleConfig("reports", "reports", true)),
            Map.entry("songs", new ModuleConfig("songs", "songs", true)),
            Map.entry("users", new ModuleConfig("users", "users", false))
    );

    public ModuleConfig getRequired(String path) {
        ModuleConfig config = modules.get(path);
        if (config == null) {
            throw new IllegalArgumentException("涓嶆敮鎸佺殑妯″潡: " + path);
        }
        return config;
    }

    public Set<String> tables() {
        return modules.values().stream().map(ModuleConfig::tableName).collect(java.util.stream.Collectors.toSet());
    }

    public boolean isAllowedTable(String tableName) {
        return tables().contains(tableName);
    }

    public List<String> moduleNames() {
        return modules.keySet().stream().sorted().toList();
    }
}
