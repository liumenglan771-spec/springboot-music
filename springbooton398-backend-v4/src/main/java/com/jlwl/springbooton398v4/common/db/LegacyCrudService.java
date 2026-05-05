package com.jlwl.springbooton398v4.common.db;

import com.jlwl.springbooton398v4.common.auth.AuthUser;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.simple.SimpleJdbcInsert;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import javax.sql.DataSource;
import java.sql.Connection;
import java.sql.DatabaseMetaData;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class LegacyCrudService {

    private static final Set<String> RESERVED_PARAMS = Set.of(
            "page", "limit", "sort", "order", "crossuserid", "crossrefid", "crossoptnum"
    );

    private final JdbcTemplate jdbcTemplate;
    private final DataSource dataSource;
    private final Map<String, List<String>> columnsCache = new ConcurrentHashMap<>();

    public LegacyCrudService(JdbcTemplate jdbcTemplate, DataSource dataSource) {
        this.jdbcTemplate = jdbcTemplate;
        this.dataSource = dataSource;
    }

    public Map<String, Object> page(ModuleConfig moduleConfig, Map<String, Object> params, AuthUser authUser) {
        String table = moduleConfig.tableName();
        List<String> columns = getColumns(table);
        Map<String, Object> filters = buildFilters(columns, params);
        applyUserScope(moduleConfig, authUser, filters, columns);

        int page = parseInt(params.get("page"), 1);
        int limit = parseInt(params.get("limit"), 10);
        String sortColumn = resolveSortColumn(params.get("sort"), columns);
        String order = resolveOrder(params.get("order"));

        String where = buildWhere(filters);
        List<Object> values = new ArrayList<>(filters.values());

        Long total = jdbcTemplate.queryForObject(
                "select count(*) from " + table + where,
                Long.class,
                values.toArray()
        );

        List<Object> pageValues = new ArrayList<>(values);
        pageValues.add(limit);
        pageValues.add((page - 1) * limit);

        List<Map<String, Object>> list = jdbcTemplate.queryForList(
                "select * from " + table + where + " order by " + sortColumn + " " + order + " limit ? offset ?",
                pageValues.toArray()
        );

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("total", total == null ? 0 : total);
        data.put("pageSize", limit);
        data.put("totalPage", total == null || total == 0 ? 0 : (int) Math.ceil(total * 1.0 / limit));
        data.put("currPage", page);
        data.put("list", list);
        return data;
    }

    public Map<String, Object> listPage(ModuleConfig moduleConfig, Map<String, Object> params) {
        return page(new ModuleConfig(moduleConfig.path(), moduleConfig.tableName(), false), params, null);
    }

    public Map<String, Object> listPage(ModuleConfig moduleConfig, Map<String, Object> params, AuthUser authUser) {
        return page(moduleConfig, params, authUser);
    }

    public List<Map<String, Object>> lists(String table, Map<String, Object> params) {
        List<String> columns = getColumns(table);
        Map<String, Object> filters = buildFilters(columns, params);
        String where = buildWhere(filters);
        return jdbcTemplate.queryForList("select * from " + table + where, filters.values().toArray());
    }

    public List<Map<String, Object>> lists(ModuleConfig moduleConfig, Map<String, Object> params, AuthUser authUser) {
        String table = moduleConfig.tableName();
        List<String> columns = getColumns(table);
        Map<String, Object> filters = buildFilters(columns, params);
        applyUserScope(moduleConfig, authUser, filters, columns);
        String where = buildWhere(filters);
        return jdbcTemplate.queryForList("select * from " + table + where, filters.values().toArray());
    }

    public Map<String, Object> queryOne(String table, Map<String, Object> params) {
        List<Map<String, Object>> rows = lists(table, params);
        return rows.isEmpty() ? null : rows.getFirst();
    }

    public Map<String, Object> queryOne(ModuleConfig moduleConfig, Map<String, Object> params, AuthUser authUser) {
        List<Map<String, Object>> rows = lists(moduleConfig, params, authUser);
        return rows.isEmpty() ? null : rows.getFirst();
    }

    public Map<String, Object> info(String table, Object id) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("select * from " + table + " where id = ? limit 1", id);
        return rows.isEmpty() ? null : rows.getFirst();
    }

    public Map<String, Object> info(ModuleConfig moduleConfig, Object id, AuthUser authUser) {
        String table = moduleConfig.tableName();
        List<String> columns = getColumns(table);
        if (shouldApplyUserScope(moduleConfig, authUser, columns)) {
            List<Map<String, Object>> rows = jdbcTemplate.queryForList(
                    "select * from " + table + " where id = ? and userid = ? limit 1",
                    id,
                    authUser.userId()
            );
            return rows.isEmpty() ? null : rows.getFirst();
        }
        return info(table, id);
    }

    public void save(ModuleConfig moduleConfig, Map<String, Object> payload, AuthUser authUser) {
        String table = moduleConfig.tableName();
        List<String> columns = getColumns(table);
        Map<String, Object> insertData = sanitizePayload(payload, columns);

        if (columns.contains("userid") && authUser != null && !insertData.containsKey("userid")) {
            insertData.put("userid", authUser.userId());
        }

        if (columns.contains("addtime") && !insertData.containsKey("addtime")) {
            insertData.put("addtime", new java.sql.Timestamp(System.currentTimeMillis()));
        }

        insertData.remove("id");
        new SimpleJdbcInsert(jdbcTemplate).withTableName(table).execute(insertData);
    }

    public void update(String table, Map<String, Object> payload) {
        List<String> columns = getColumns(table);
        Map<String, Object> updateData = sanitizePayload(payload, columns);
        Object id = updateData.remove("id");
        if (id == null) {
            throw new IllegalArgumentException("更新缺少 id");
        }
        if (updateData.isEmpty()) {
            return;
        }

        StringBuilder sql = new StringBuilder("update ").append(table).append(" set ");
        List<Object> values = new ArrayList<>();
        int index = 0;
        for (Map.Entry<String, Object> entry : updateData.entrySet()) {
            if (index++ > 0) {
                sql.append(", ");
            }
            sql.append(entry.getKey()).append(" = ?");
            values.add(entry.getValue());
        }
        sql.append(" where id = ?");
        values.add(id);
        jdbcTemplate.update(sql.toString(), values.toArray());
    }

    public int update(ModuleConfig moduleConfig, Map<String, Object> payload, AuthUser authUser) {
        String table = moduleConfig.tableName();
        List<String> columns = getColumns(table);
        Map<String, Object> updateData = sanitizePayload(payload, columns);
        Object id = updateData.remove("id");
        if (id == null) {
            throw new IllegalArgumentException("更新缺少 id");
        }
        if (updateData.isEmpty()) {
            return 0;
        }

        StringBuilder sql = new StringBuilder("update ").append(table).append(" set ");
        List<Object> values = new ArrayList<>();
        int index = 0;
        for (Map.Entry<String, Object> entry : updateData.entrySet()) {
            if (index++ > 0) {
                sql.append(", ");
            }
            sql.append(entry.getKey()).append(" = ?");
            values.add(entry.getValue());
        }
        sql.append(" where id = ?");
        values.add(id);
        if (shouldApplyUserScope(moduleConfig, authUser, columns)) {
            sql.append(" and userid = ?");
            values.add(authUser.userId());
        }
        return jdbcTemplate.update(sql.toString(), values.toArray());
    }

    public void delete(String table, Collection<?> ids) {
        if (ids == null || ids.isEmpty()) {
            return;
        }
        String placeholders = String.join(",", ids.stream().map(id -> "?").toList());
        jdbcTemplate.update("delete from " + table + " where id in (" + placeholders + ")", ids.toArray());
    }

    public int delete(ModuleConfig moduleConfig, Collection<?> ids, AuthUser authUser) {
        if (ids == null || ids.isEmpty()) {
            return 0;
        }
        String table = moduleConfig.tableName();
        List<String> columns = getColumns(table);
        String placeholders = String.join(",", ids.stream().map(id -> "?").toList());
        List<Object> values = new ArrayList<>(ids);
        StringBuilder sql = new StringBuilder("delete from ")
                .append(table)
                .append(" where id in (")
                .append(placeholders)
                .append(")");
        if (shouldApplyUserScope(moduleConfig, authUser, columns)) {
            sql.append(" and userid = ?");
            values.add(authUser.userId());
        }
        return jdbcTemplate.update(sql.toString(), values.toArray());
    }

    public List<String> option(String table, String column) {
        List<String> columns = getColumns(table);
        if (!columns.contains(column)) {
            return List.of();
        }
        return jdbcTemplate.query(
                "select distinct " + column + " from " + table + " where " + column + " is not null and " + column + " <> '' order by " + column,
                (rs, rowNum) -> rs.getString(1)
        );
    }

    public long count(ModuleConfig moduleConfig, Map<String, Object> params, AuthUser authUser) {
        String table = moduleConfig.tableName();
        List<String> columns = getColumns(table);
        Map<String, Object> filters = buildFilters(columns, params);
        applyUserScope(moduleConfig, authUser, filters, columns);
        String where = buildWhere(filters);
        List<Object> values = new ArrayList<>(filters.values());
        Long total = jdbcTemplate.queryForObject("select count(*) from " + table + where, Long.class, values.toArray());
        return total == null ? 0 : total;
    }

    public long remindCount(ModuleConfig moduleConfig, String columnName, String type, Map<String, Object> params, AuthUser authUser) {
        String table = moduleConfig.tableName();
        List<String> columns = getColumns(table);
        if (!columns.contains(columnName)) {
            return 0;
        }

        Map<String, Object> filters = buildFilters(columns, params);
        applyUserScope(moduleConfig, authUser, filters, columns);

        StringBuilder sql = new StringBuilder("select count(*) from ").append(table).append(" where 1=1");
        List<Object> values = new ArrayList<>();
        for (Map.Entry<String, Object> entry : filters.entrySet()) {
            sql.append(" and ").append(entry.getKey()).append(" = ?");
            values.add(entry.getValue());
        }

        if ("2".equals(type)) {
            Object remindStart = params.get("remindstart");
            Object remindEnd = params.get("remindend");
            if (remindStart != null && StringUtils.hasText(String.valueOf(remindStart))) {
                sql.append(" and ").append(columnName).append(" >= ?");
                values.add(java.time.LocalDate.now().plusDays(Long.parseLong(String.valueOf(remindStart))));
            }
            if (remindEnd != null && StringUtils.hasText(String.valueOf(remindEnd))) {
                sql.append(" and ").append(columnName).append(" <= ?");
                values.add(java.time.LocalDate.now().plusDays(Long.parseLong(String.valueOf(remindEnd))));
            }
        } else {
            Object remindStart = params.get("remindstart");
            Object remindEnd = params.get("remindend");
            if (remindStart != null && StringUtils.hasText(String.valueOf(remindStart))) {
                sql.append(" and ").append(columnName).append(" >= ?");
                values.add(remindStart);
            }
            if (remindEnd != null && StringUtils.hasText(String.valueOf(remindEnd))) {
                sql.append(" and ").append(columnName).append(" <= ?");
                values.add(remindEnd);
            }
        }

        Long total = jdbcTemplate.queryForObject(sql.toString(), Long.class, values.toArray());
        return total == null ? 0 : total;
    }

    public void incrementFields(String table, Object id, Map<String, Object> updates) {
        if (updates == null || updates.isEmpty()) {
            return;
        }
        StringBuilder sql = new StringBuilder("update ").append(table).append(" set ");
        List<Object> values = new ArrayList<>();
        int index = 0;
        for (Map.Entry<String, Object> entry : updates.entrySet()) {
            if (index++ > 0) {
                sql.append(", ");
            }
            sql.append(entry.getKey()).append(" = ?");
            values.add(entry.getValue());
        }
        sql.append(" where id = ?");
        values.add(id);
        jdbcTemplate.update(sql.toString(), values.toArray());
    }

    private void applyUserScope(ModuleConfig moduleConfig, AuthUser authUser, Map<String, Object> filters, List<String> columns) {
        if (!shouldApplyUserScope(moduleConfig, authUser, columns)) {
            return;
        }
        filters.put("userid", authUser.userId());
    }

    private boolean shouldApplyUserScope(ModuleConfig moduleConfig, AuthUser authUser, List<String> columns) {
        return moduleConfig.userScoped()
                && authUser != null
                && !authUser.isAdmin()
                && columns.contains("userid");
    }

    private Map<String, Object> buildFilters(List<String> columns, Map<String, Object> params) {
        Map<String, Object> filters = new LinkedHashMap<>();
        for (Map.Entry<String, Object> entry : params.entrySet()) {
            String key = entry.getKey();
            Object value = entry.getValue();
            if (RESERVED_PARAMS.contains(key) || !columns.contains(key) || value == null) {
                continue;
            }
            if (value instanceof String stringValue && !StringUtils.hasText(stringValue)) {
                continue;
            }
            filters.put(key, value);
        }
        return filters;
    }

    private String buildWhere(Map<String, Object> filters) {
        if (filters.isEmpty()) {
            return "";
        }
        String joined = filters.entrySet().stream()
                .map(entry -> entry.getValue() instanceof String value && (value.contains("%") || value.contains("_"))
                        ? entry.getKey() + " like ?"
                        : entry.getKey() + " = ?")
                .reduce((a, b) -> a + " and " + b)
                .orElse("");
        return " where " + joined;
    }

    private String resolveSortColumn(Object sort, List<String> columns) {
        if (sort instanceof String sortColumn && columns.contains(sortColumn)) {
            return sortColumn;
        }
        return columns.contains("id") ? "id" : columns.getFirst();
    }

    private String resolveOrder(Object order) {
        if (order instanceof String orderString && "asc".equalsIgnoreCase(orderString)) {
            return "asc";
        }
        return "desc";
    }

    private int parseInt(Object value, int defaultValue) {
        if (value == null) {
            return defaultValue;
        }
        try {
            return Integer.parseInt(String.valueOf(value));
        } catch (NumberFormatException exception) {
            return defaultValue;
        }
    }

    private Map<String, Object> sanitizePayload(Map<String, Object> payload, List<String> columns) {
        Map<String, Object> result = new HashMap<>();
        for (Map.Entry<String, Object> entry : payload.entrySet()) {
            if (columns.contains(entry.getKey()) && entry.getValue() != null) {
                result.put(entry.getKey(), entry.getValue());
            }
        }
        return result;
    }

    private List<String> getColumns(String table) {
        return columnsCache.computeIfAbsent(table, this::loadColumns);
    }

    private List<String> loadColumns(String table) {
        try (Connection connection = dataSource.getConnection()) {
            DatabaseMetaData metaData = connection.getMetaData();
            try (ResultSet rs = metaData.getColumns(connection.getCatalog(), null, table, "%")) {
                List<String> columns = new ArrayList<>();
                while (rs.next()) {
                    columns.add(rs.getString("COLUMN_NAME"));
                }
                if (columns.isEmpty()) {
                    throw new IllegalArgumentException("找不到表结构: " + table);
                }
                return columns;
            }
        } catch (SQLException exception) {
            throw new IllegalStateException("读取表结构失败: " + table, exception);
        }
    }
}
