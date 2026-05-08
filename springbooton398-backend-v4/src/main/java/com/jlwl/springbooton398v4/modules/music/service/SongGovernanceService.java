package com.jlwl.springbooton398v4.modules.music.service;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

@Service
public class SongGovernanceService {

    private final JdbcTemplate jdbcTemplate;

    public SongGovernanceService(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public void ensureSongGovernanceColumns() {
        ensureColumnExists("songs", "copyright_statement",
                "alter table songs add column copyright_statement varchar(500) not null default '' comment 'copyright statement'");
        ensureColumnExists("songs", "license_type",
                "alter table songs add column license_type varchar(100) not null default 'original' comment 'license type'");
        ensureColumnExists("songs", "license_expire_time",
                "alter table songs add column license_expire_time date default null comment 'license expire time'");
        ensureColumnExists("songs", "audit_status",
                "alter table songs add column audit_status varchar(40) not null default 'approved' comment 'audit status'");
        ensureColumnExists("songs", "original_claim",
                "alter table songs add column original_claim varchar(40) not null default 'original' comment 'original claim'");

        jdbcTemplate.update("update songs set audit_status = 'approved' where audit_status is null or audit_status = ''");
        jdbcTemplate.update("update songs set license_type = 'original' where license_type is null or license_type = ''");
        jdbcTemplate.update("update songs set original_claim = 'original' where original_claim is null or original_claim = ''");
        jdbcTemplate.update("update songs set copyright_statement = '' where copyright_statement is null");
    }

    private void ensureColumnExists(String tableName, String columnName, String ddl) {
        Long count = jdbcTemplate.queryForObject("""
                select count(*)
                from information_schema.columns
                where table_schema = database()
                  and table_name = ?
                  and column_name = ?
                """, Long.class, tableName, columnName);
        if (count == null || count == 0L) {
            jdbcTemplate.execute(ddl);
        }
    }
}
