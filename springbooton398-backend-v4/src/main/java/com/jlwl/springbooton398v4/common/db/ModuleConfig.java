package com.jlwl.springbooton398v4.common.db;

public record ModuleConfig(
        String path,
        String tableName,
        boolean userScoped
) {
}

