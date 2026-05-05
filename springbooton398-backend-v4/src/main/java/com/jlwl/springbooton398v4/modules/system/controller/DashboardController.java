package com.jlwl.springbooton398v4.modules.system.controller;

import com.jlwl.springbooton398v4.common.auth.AuthUser;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.legacy.R;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.sql.Timestamp;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/system")
public class DashboardController {

    private final JdbcTemplate jdbcTemplate;

    public DashboardController(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @GetMapping("/dashboard")
    public R dashboard(HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        Map<String, Object> data = new LinkedHashMap<>();
        data.put("viewer", Map.of(
                "role", authUser.role(),
                "username", authUser.username(),
                "tableName", authUser.tableName()
        ));
        data.put("summary", summary());
        data.put("trend", trend());
        data.put("categoryDistribution", categoryDistribution());
        data.put("recentSongs", recentSongs());
        data.put("topSongs", topSongs());
        data.put("recentArticles", recentArticles());
        data.put("pendingReports", pendingReports());
        data.put("recentComments", recentComments());
        data.put("topCreators", topCreators());
        return R.ok().putValue("data", data);
    }

    private Map<String, Object> summary() {
        Map<String, Object> summary = new LinkedHashMap<>();
        summary.put("userCount", queryLong("select count(*) from users"));
        summary.put("adminCount", queryLong("select count(*) from admins"));
        summary.put("songCount", queryLong("select count(*) from songs"));
        summary.put("categoryCount", queryLong("select count(*) from categories"));
        summary.put("articleCount", queryLong("select count(*) from articles"));
        summary.put("reportCount", queryLong("select count(*) from reports"));
        summary.put("pendingReportCount", queryLong("select count(*) from reports where coalesce(nullif(trim(sfsh), ''), 'pending') = 'pending'"));
        summary.put("reviewedReportCount", queryLong("select count(*) from reports where coalesce(sfsh, '') in ('approved', 'rejected')"));
        summary.put("playCount", queryLong("select coalesce(sum(clicknum), 0) from songs"));
        summary.put("commentCount", queryLong("select count(*) from comments"));
        summary.put("favoriteCount", queryLong("select count(*) from interactions where tablename = 'songs' and type = '1'"));
        summary.put("likeCount", queryLong("select count(*) from interactions where tablename = 'songs' and type = '21'"));
        return summary;
    }

    private List<Map<String, Object>> trend() {
        LocalDate today = LocalDate.now();
        LocalDate start = today.minusDays(6);
        Timestamp startTime = Timestamp.valueOf(start.atStartOfDay());

        Map<String, Long> songMap = queryTrendMap("""
                select date_format(addtime, '%Y-%m-%d') as day, count(*) as total
                from songs
                where addtime >= ?
                group by date(addtime)
                order by day asc
                """, startTime);
        Map<String, Long> userMap = queryTrendMap("""
                select date_format(addtime, '%Y-%m-%d') as day, count(*) as total
                from users
                where addtime >= ?
                group by date(addtime)
                order by day asc
                """, startTime);
        Map<String, Long> reportMap = queryTrendMap("""
                select date_format(addtime, '%Y-%m-%d') as day, count(*) as total
                from reports
                where addtime >= ?
                group by date(addtime)
                order by day asc
                """, startTime);
        Map<String, Long> articleMap = queryTrendMap("""
                select date_format(addtime, '%Y-%m-%d') as day, count(*) as total
                from articles
                where addtime >= ?
                group by date(addtime)
                order by day asc
                """, startTime);

        List<Map<String, Object>> list = new ArrayList<>();
        for (int i = 0; i < 7; i += 1) {
            LocalDate day = start.plusDays(i);
            String key = day.toString();
            list.add(Map.of(
                    "date", key,
                    "songs", songMap.getOrDefault(key, 0L),
                    "users", userMap.getOrDefault(key, 0L),
                    "reports", reportMap.getOrDefault(key, 0L),
                    "articles", articleMap.getOrDefault(key, 0L)
            ));
        }
        return list;
    }

    private List<Map<String, Object>> categoryDistribution() {
        return jdbcTemplate.queryForList("""
                select coalesce(nullif(trim(categories), ''), 'Uncategorized') as name,
                       count(*) as value
                from songs
                group by coalesce(nullif(trim(categories), ''), 'Uncategorized')
                order by value desc, name asc
                limit 8
                """);
    }

    private List<Map<String, Object>> recentSongs() {
        return jdbcTemplate.queryForList("""
                select id,
                       yinlemingcheng,
                       yonghuxingming,
                       yonghuzhanghao,
                       categories,
                       quyu,
                       shipinfengmian,
                       addtime,
                       fabushijian,
                       coalesce(clicknum, 0) as clicknum,
                       coalesce(thumbsupnum, 0) as thumbsupnum
                from songs
                order by addtime desc, id desc
                limit 6
                """);
    }

    private List<Map<String, Object>> topSongs() {
        return jdbcTemplate.queryForList("""
                select id,
                       yinlemingcheng,
                       yonghuxingming,
                       categories,
                       shipinfengmian,
                       coalesce(clicknum, 0) as clicknum,
                       coalesce(thumbsupnum, 0) as thumbsupnum
                from songs
                order by coalesce(clicknum, 0) desc, coalesce(thumbsupnum, 0) desc, id desc
                limit 5
                """);
    }

    private List<Map<String, Object>> recentArticles() {
        return jdbcTemplate.queryForList("""
                select id,
                       title,
                       picture,
                       introduction,
                       addtime
                from articles
                order by addtime desc, id desc
                limit 5
                """);
    }

    private List<Map<String, Object>> pendingReports() {
        return jdbcTemplate.queryForList("""
                select id,
                       yinlemingcheng,
                       jubaoyuanyin,
                       coalesce(sfsh, 'pending') as sfsh,
                       shhf,
                       addtime
                from reports
                where coalesce(nullif(trim(sfsh), ''), 'pending') = 'pending'
                order by addtime desc, id desc
                limit 6
                """);
    }

    private List<Map<String, Object>> recentComments() {
        return jdbcTemplate.queryForList("""
                select c.id,
                       c.nickname,
                       c.content,
                       c.reply,
                       c.addtime,
                       y.id as songId,
                       y.yinlemingcheng,
                       y.yonghuxingming
                from comments c
                left join songs y on y.id = c.refid
                order by c.addtime desc, c.id desc
                limit 6
                """);
    }

    private List<Map<String, Object>> topCreators() {
        return jdbcTemplate.queryForList("""
                select coalesce(nullif(trim(yonghuxingming), ''), nullif(trim(yonghuzhanghao), ''), 'Unknown creator') as name,
                       count(*) as songCount,
                       coalesce(sum(clicknum), 0) as playCount,
                       coalesce(sum(thumbsupnum), 0) as likeCount
                from songs
                group by coalesce(nullif(trim(yonghuxingming), ''), nullif(trim(yonghuzhanghao), ''), 'Unknown creator')
                order by playCount desc, likeCount desc, songCount desc, name asc
                limit 6
                """);
    }

    private Map<String, Long> queryTrendMap(String sql, Object... args) {
        Map<String, Long> result = new LinkedHashMap<>();
        List<Map<String, Object>> rows = jdbcTemplate.queryForList(sql, args);
        for (Map<String, Object> row : rows) {
            String day = String.valueOf(row.get("day"));
            result.put(day, toLong(row.get("total")));
        }
        return result;
    }

    private long queryLong(String sql, Object... args) {
        return toLong(jdbcTemplate.queryForObject(sql, Object.class, args));
    }

    private long toLong(Object value) {
        if (value instanceof Number number) {
            return number.longValue();
        }
        if (value == null) {
            return 0L;
        }
        return Long.parseLong(String.valueOf(value));
    }
}
