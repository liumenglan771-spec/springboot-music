package com.jlwl.springbooton398v4.modules.reports.controller;

import com.jlwl.springbooton398v4.common.auth.AuthUser;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import com.jlwl.springbooton398v4.common.legacy.R;
import com.jlwl.springbooton398v4.modules.music.service.SongGovernanceService;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/reports")
public class ReportsController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    private final JdbcTemplate jdbcTemplate;
    private final SongGovernanceService songGovernanceService;

    public ReportsController(LegacyCrudService legacyCrudService,
                             ModuleRegistry moduleRegistry,
                             JdbcTemplate jdbcTemplate,
                             SongGovernanceService songGovernanceService) {
        super(moduleRegistry.getRequired("reports"), legacyCrudService);
        this.jdbcTemplate = jdbcTemplate;
        this.songGovernanceService = songGovernanceService;
    }

    @Override
    @GetMapping("/page")
    public R page(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        Map<String, Object> data = legacyCrudService().page(moduleConfig(), params, authUser);
        return R.ok().putValue("data", sanitizePage(data));
    }

    @Override
    @GetMapping("/list")
    public R list(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadCollection(authUser)) {
            return forbidden();
        }
        Map<String, Object> data = legacyCrudService().listPage(moduleConfig(), params, authUser);
        return R.ok().putValue("data", sanitizePage(data));
    }

    @Override
    @GetMapping("/lists")
    public R lists(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadCollection(authUser)) {
            return forbidden();
        }
        List<Map<String, Object>> rows = legacyCrudService().lists(moduleConfig(), params, authUser);
        return R.ok().putValue("data", rows.stream().map(this::sanitizeReportRow).toList());
    }

    @Override
    @GetMapping("/query")
    public R query(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadCollection(authUser)) {
            return forbidden();
        }
        Map<String, Object> row = legacyCrudService().queryOne(moduleConfig(), params, authUser);
        return R.ok("鏌ヨ鎴愬姛").putValue("data", sanitizeReportRow(row));
    }

    @Override
    @GetMapping("/info/{id}")
    public R info(@PathVariable Object id, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadRecord(authUser, id)) {
            return forbidden();
        }
        return R.ok().putValue("data", enrichReportDetail(readRecord(id, authUser)));
    }

    @Override
    @GetMapping("/detail/{id}")
    public R detail(@PathVariable Object id, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadRecord(authUser, id)) {
            return forbidden();
        }
        return R.ok().putValue("data", enrichReportDetail(readRecord(id, authUser)));
    }

    @Override
    @PostMapping("/save")
    public R save(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!authUser.isAdmin()) {
            return forbidden();
        }
        legacyCrudService().save(moduleConfig(), normalizeReportPayload(payload, authUser), authUser);
        return R.ok();
    }

    @Override
    @PostMapping("/add")
    public R add(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!authUser.isAdmin()) {
            return forbidden();
        }
        legacyCrudService().save(moduleConfig(), normalizeReportPayload(payload, authUser), authUser);
        return R.ok();
    }

    @Override
    @PostMapping("/update")
    public R update(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!authUser.isAdmin()) {
            return forbidden();
        }
        Map<String, Object> safePayload = new LinkedHashMap<>(payload);
        safePayload.remove("reporterid");
        safePayload.remove("yonghuzhanghao");
        safePayload.remove("yonghuxingming");
        int updated = legacyCrudService().update(moduleConfig(), safePayload, authUser);
        if (updated <= 0) {
            return R.error(404, "璁板綍涓嶅瓨鍦ㄦ垨鏃犳潈鎿嶄綔");
        }
        afterUpdate(safePayload);
        return R.ok();
    }

    @Override
    @PostMapping("/delete")
    public R delete(@RequestBody java.util.List<Object> ids, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!authUser.isAdmin()) {
            return forbidden();
        }
        int deleted = legacyCrudService().delete(moduleConfig(), ids, authUser);
        if (deleted <= 0) {
            return R.error(404, "璁板綍涓嶅瓨鍦ㄦ垨鏃犳潈鎿嶄綔");
        }
        return R.ok();
    }

    @PostMapping("/audit")
    public R audit(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!authUser.isAdmin()) {
            return forbidden();
        }
        Long reportId = toLong(payload.get("id"));
        if (reportId <= 0) {
            return R.error("缂哄皯涓炬姤璁板綍");
        }

        String status = normalizeAuditStatus(payload.get("sfsh"));
        String reply = firstNonBlank(payload.get("shhf"));
        int updated = jdbcTemplate.update(
                "update reports set sfsh = ?, shhf = ? where id = ?",
                status,
                reply,
                reportId
        );
        if (updated <= 0) {
            return R.error("Report does not exist");
        }
        applyReportAuditToSong(reportId, status);
        return R.ok();
    }

    private void applyReportAuditToSong(Long reportId, String status) {
        if (!"approved".equals(status)) {
            return;
        }
        songGovernanceService.ensureSongGovernanceColumns();
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                select songid
                from reports
                where id = ? and songid is not null
                limit 1
                """, reportId);
        if (rows.isEmpty()) {
            return;
        }
        Long songId = toLong(rows.getFirst().get("songid"));
        if (songId > 0) {
            jdbcTemplate.update("update songs set audit_status = 'rejected' where id = ?", songId);
        }
    }

    private Map<String, Object> sanitizePage(Map<String, Object> data) {
        Map<String, Object> sanitized = new LinkedHashMap<>(data);
        Object list = sanitized.get("list");
        if (list instanceof List<?> rows) {
            sanitized.put("list", rows.stream().map(this::sanitizeReportRow).toList());
        }
        return sanitized;
    }

    private Map<String, Object> sanitizeReportRow(Object row) {
        if (!(row instanceof Map<?, ?> source)) {
            return null;
        }
        Map<String, Object> sanitized = new LinkedHashMap<>();
        for (Map.Entry<?, ?> entry : source.entrySet()) {
            String key = String.valueOf(entry.getKey());
            if (isHiddenReporterField(key)) {
                continue;
            }
            sanitized.put(key, entry.getValue());
        }
        sanitized.put("reportTime", reportTimeFor(sanitized.get("id"), sanitized.get("addtime")));
        if ("comment".equals(String.valueOf(sanitized.get("reporttype")))) {
            String commentPublishTime = commentPublishTimeFor(sanitized.get("commentid"));
            if (!commentPublishTime.isEmpty()) {
                sanitized.put("commentPublishTime", commentPublishTime);
            }
        }
        return sanitized;
    }

    private Map<String, Object> enrichReportDetail(Map<String, Object> row) {
        Long reporterId = row == null ? 0L : toLong(row.get("reporterid"));
        Map<String, Object> sanitized = sanitizeReportRow(row);
        if (sanitized != null) {
            enrichReporterProfile(sanitized, reporterId);
        }
        return sanitized;
    }

    private void enrichReporterProfile(Map<String, Object> report, Long reporterId) {
        if (reporterId <= 0) {
            return;
        }
        try {
            List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                    select yonghuzhanghao, yonghuxingming
                    from users
                    where id = ?
                    limit 1
                    """, reporterId);
            if (rows.isEmpty()) {
                report.putIfAbsent("reporterLabel", "用户 #" + reporterId);
                return;
            }
            Map<String, Object> user = rows.getFirst();
            String account = firstNonBlank(user.get("yonghuzhanghao"));
            String name = firstNonBlank(user.get("yonghuxingming"));
            if (!account.isEmpty()) {
                report.put("reporterUsername", account);
            }
            if (!name.isEmpty()) {
                report.put("reporterName", name);
            }
            report.put("reporterLabel", firstNonBlank(name, account, "用户 #" + reporterId));
        } catch (RuntimeException ignored) {
            report.putIfAbsent("reporterLabel", "用户 #" + reporterId);
        }
    }

    private String reportTimeFor(Object reportIdValue, Object fallbackValue) {
        Long reportId = toLong(reportIdValue);
        if (reportId <= 0) {
            return firstNonBlank(fallbackValue);
        }
        try {
            List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                    select date_format(addtime, '%Y-%m-%d %H:%i:%s') as reportTime
                    from reports
                    where id = ?
                    limit 1
                    """, reportId);
            if (rows.isEmpty()) {
                return firstNonBlank(fallbackValue);
            }
            return firstNonBlank(rows.getFirst().get("reportTime"), fallbackValue);
        } catch (RuntimeException ignored) {
            return firstNonBlank(fallbackValue);
        }
    }

    private String commentPublishTimeFor(Object commentIdValue) {
        Long commentId = toLong(commentIdValue);
        if (commentId <= 0) {
            return "";
        }
        try {
            List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                    select date_format(addtime, '%Y-%m-%d %H:%i:%s') as publishTime
                    from comments
                    where id = ?
                    limit 1
                    """, commentId);
            if (rows.isEmpty()) {
                return "";
            }
            return firstNonBlank(rows.getFirst().get("publishTime"));
        } catch (RuntimeException ignored) {
            return "";
        }
    }

    private boolean isHiddenReporterField(String key) {
        return "reporterid".equalsIgnoreCase(key)
                || "reporterName".equalsIgnoreCase(key)
                || "reporterUsername".equalsIgnoreCase(key)
                || "reporterLabel".equalsIgnoreCase(key);
    }

    private String normalizeAuditStatus(Object value) {
        String status = String.valueOf(value == null ? "" : value).trim();
        if ("approved".equalsIgnoreCase(status) || "pass".equalsIgnoreCase(status) || "yes".equalsIgnoreCase(status)) {
            return "approved";
        }
        if ("pending".equalsIgnoreCase(status) || "no".equalsIgnoreCase(status)) {
            return "pending";
        }
        return "rejected";
    }

    private Map<String, Object> normalizeReportPayload(Map<String, Object> payload, AuthUser authUser) {
        Map<String, Object> normalized = new LinkedHashMap<>(payload);
        normalized.put("reporterid", authUser.userId());
        if (isBlank(normalized.get("reporttype"))) {
            normalized.put("reporttype", "song");
        }
        if (isBlank(normalized.get("sfsh"))) {
            normalized.put("sfsh", "pending");
        }
        if (!normalized.containsKey("shhf")) {
            normalized.put("shhf", "");
        }

        Long songId = toLong(normalized.get("songid"));
        if (songId > 0) {
            applySongTarget(normalized, songId);
        }

        return normalized;
    }

    private void applySongTarget(Map<String, Object> payload, Long songId) {
        List<Map<String, Object>> songs = jdbcTemplate.queryForList("""
                select id,
                       yinlemingcheng,
                       fabushijian,
                       jianjie,
                       yonghuzhanghao,
                       yonghuxingming,
                       userid
                from songs
                where id = ?
                limit 1
                """, songId);
        if (songs.isEmpty()) {
            return;
        }

        Map<String, Object> song = songs.getFirst();
        payload.put("songid", song.get("id"));
        payload.put("yinlemingcheng", song.get("yinlemingcheng"));
        payload.put("fabushijian", song.get("fabushijian"));
        payload.put("shipinjianjie", firstNonBlank(song.get("jianjie"), payload.get("shipinjianjie")));
        payload.put("yonghuzhanghao", song.get("yonghuzhanghao"));
        payload.put("yonghuxingming", song.get("yonghuxingming"));
        payload.put("userid", song.get("userid"));
    }

    private boolean isBlank(Object value) {
        return value == null || String.valueOf(value).trim().isEmpty();
    }

    private String firstNonBlank(Object... values) {
        for (Object value : values) {
            if (!isBlank(value)) {
                return String.valueOf(value).trim();
            }
        }
        return "";
    }

    private Long toLong(Object value) {
        if (value instanceof Number number) {
            return number.longValue();
        }
        if (isBlank(value)) {
            return 0L;
        }
        return Long.parseLong(String.valueOf(value));
    }
}
