package com.jlwl.springbooton398v4.modules.music.controller;

import com.jlwl.springbooton398v4.common.auth.IgnoreAuth;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.legacy.R;
import com.jlwl.springbooton398v4.modules.music.service.SongGovernanceService;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.sql.Timestamp;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/public")
public class PublicMusicController {

    private final JdbcTemplate jdbcTemplate;
    private final SongGovernanceService songGovernanceService;

    public PublicMusicController(JdbcTemplate jdbcTemplate, SongGovernanceService songGovernanceService) {
        this.jdbcTemplate = jdbcTemplate;
        this.songGovernanceService = songGovernanceService;
    }

    @IgnoreAuth
    @GetMapping("/categories")
    public R categories() {
        songGovernanceService.ensureSongGovernanceColumns();
        List<Map<String, Object>> categories = jdbcTemplate.queryForList("""
                select yf.categories as name, count(yx.id) as songCount
                from categories yf
                left join songs yx on yx.categories = yf.categories and coalesce(yx.audit_status, 'approved') = 'approved'
                group by yf.categories
                order by yf.id asc
                """);
        return R.ok().putValue("data", categories);
    }

    @IgnoreAuth
    @GetMapping("/songs")
    public R songs(@RequestParam(required = false) String keyword,
                   @RequestParam(required = false) String category,
                   @RequestParam(required = false) String area,
                   @RequestParam(required = false, defaultValue = "hot") String sort,
                   @RequestParam(required = false, defaultValue = "1") Integer page,
                   @RequestParam(required = false, defaultValue = "12") Integer limit) {
        songGovernanceService.ensureSongGovernanceColumns();

        int safePage = Math.max(page == null ? 1 : page, 1);
        int safeLimit = Math.max(limit == null ? 12 : limit, 1);
        int offset = (safePage - 1) * safeLimit;

        QueryParts queryParts = buildSongWhere(keyword, category, area);
        String orderBy = resolveSort(sort);

        Long total = jdbcTemplate.queryForObject(
                "select count(*) from songs" + queryParts.where(),
                Long.class,
                queryParts.params().toArray()
        );

        List<Object> pageValues = new ArrayList<>(queryParts.params());
        pageValues.add(safeLimit);
        pageValues.add(offset);

        List<Map<String, Object>> list = jdbcTemplate.queryForList(songSelectSql() + queryParts.where() + " order by " + orderBy + " limit ? offset ?",
                pageValues.toArray()
        );

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("list", list);
        data.put("total", total == null ? 0 : total);
        data.put("currPage", safePage);
        data.put("pageSize", safeLimit);
        data.put("totalPage", total == null || total == 0 ? 0 : (int) Math.ceil(total * 1.0 / safeLimit));
        return R.ok().putValue("data", data);
    }

    @IgnoreAuth
    @GetMapping("/home")
    public R home(@RequestParam(required = false) String keyword,
                  @RequestParam(required = false) String category,
                  @RequestParam(required = false) String area,
                  @RequestParam(required = false, defaultValue = "hot") String sort) {
        songGovernanceService.ensureSongGovernanceColumns();

        QueryParts queryParts = buildSongWhere(keyword, category, area);
        String orderBy = resolveSort(sort);

        List<Map<String, Object>> allSongs = jdbcTemplate.queryForList(
                songSelectSql() + queryParts.where() + " order by " + orderBy + " limit 24",
                queryParts.params().toArray()
        );

        List<Map<String, Object>> hotSongs = allSongs.size() > 8 ? new ArrayList<>(allSongs.subList(0, 8)) : allSongs;

        List<Map<String, Object>> singers = jdbcTemplate.queryForList("""
                        select yonghuxingming as name,
                               max(shipinfengmian) as cover,
                               max(categories) as category,
                               count(*) as songCount,
                               max(clicknum) as maxClick
                        from songs
                        """ + queryParts.where() + """
                        and ifnull(yonghuxingming, '') <> ''
                        group by yonghuxingming
                        order by songCount desc, maxClick desc, name asc
                        limit 18
                        """,
                queryParts.params().toArray()
        );

        List<Map<String, Object>> categories = jdbcTemplate.queryForList("""
                select yf.categories as name, count(yx.id) as songCount
                from categories yf
                left join songs yx on yx.categories = yf.categories and coalesce(yx.audit_status, 'approved') = 'approved'
                group by yf.categories
                order by yf.id asc
                """);

        List<Map<String, Object>> banners = jdbcTemplate.queryForList("""
                select id, name, value
                from banners
                where ifnull(value, '') <> ''
                order by id desc
                limit 5
                """);
        if (banners.isEmpty()) {
            banners = allSongs.size() > 5 ? new ArrayList<>(allSongs.subList(0, 5)) : allSongs;
        }

        List<Map<String, Object>> articleList = jdbcTemplate.queryForList("""
                select id, title, introduction, picture, content, addtime
                from articles
                order by id desc
                limit 4
                """);

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("banners", banners);
        data.put("hotSongs", hotSongs);
        data.put("singers", singers);
        data.put("categories", categories);
        data.put("articleList", articleList);
        data.put("total", allSongs.size());
        return R.ok().putValue("data", data);
    }

    @IgnoreAuth
    @GetMapping("/songs/{id}")
    public R songDetail(@PathVariable Long id) {
        songGovernanceService.ensureSongGovernanceColumns();
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                select *
                from songs
                where id = ? and coalesce(audit_status, 'approved') = 'approved'
                limit 1
                """, id);
        if (rows.isEmpty()) {
            return R.error("song not found");
        }
        Map<String, Object> song = rows.getFirst();

        Timestamp clickTime = new Timestamp(System.currentTimeMillis());
        jdbcTemplate.update("update songs set clicknum = ifnull(clicknum,0) + 1, clicktime = ? where id = ?", clickTime, id);
        Long clickNum = jdbcTemplate.queryForObject(
                "select ifnull(clicknum,0) from songs where id = ?",
                Long.class,
                id
        );
        song.put("clicknum", clickNum);
        song.put("clicktime", clickTime);

        List<Map<String, Object>> comments = jdbcTemplate.queryForList("""
                select id,refid,userid,nickname,content,reply,addtime
                from comments
                where refid = ?
                order by addtime desc
                limit 20
                """, id);

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("song", song);
        data.put("comments", comments);
        return R.ok().putValue("data", data);
    }

    @IgnoreAuth
    @GetMapping("/songs/{id}/comments")
    public R comments(@PathVariable Long id,
                      @RequestParam(required = false, defaultValue = "1") Integer page,
                      @RequestParam(required = false, defaultValue = "10") Integer limit,
                      HttpServletRequest request) {
        ensureCommentTables();
        songGovernanceService.ensureSongGovernanceColumns();
        int safePage = Math.max(page == null ? 1 : page, 1);
        int safeLimit = Math.max(limit == null ? 10 : limit, 1);
        int offset = (safePage - 1) * safeLimit;
        var authUser = RequestAuthHolder.getCurrentUser(request);

        Long total = jdbcTemplate.queryForObject(
                "select count(*) from comments where refid = ?",
                Long.class,
                id
        );

        List<Map<String, Object>> list = jdbcTemplate.queryForList("""
                select id,refid,userid,nickname,content,reply,addtime
                from comments
                where refid = ?
                order by addtime desc
                limit ? offset ?
                """, id, safeLimit, offset);

        for (Map<String, Object> item : list) {
            Long commentId = toLong(item.get("id"));
            Long likeCount = jdbcTemplate.queryForObject(
                    "select count(*) from comment_likes where comment_id = ?",
                    Long.class,
                    commentId
            );
            boolean liked = false;
            if (authUser != null) {
                List<Map<String, Object>> likedRows = jdbcTemplate.queryForList("""
                        select id
                        from comment_likes
                        where comment_id = ? and user_id = ?
                        limit 1
                        """, commentId, authUser.userId());
                liked = !likedRows.isEmpty();
            }
            List<Map<String, Object>> replies = jdbcTemplate.queryForList("""
                    select id,
                           comment_id as commentId,
                           song_id as songId,
                           user_id as userid,
                           nickname,
                           content,
                           addtime
                    from comment_replies
                    where comment_id = ?
                    order by addtime asc, id asc
                    """, commentId);

            item.put("likeCount", likeCount == null ? 0L : likeCount);
            item.put("liked", liked);
            item.put("replies", replies);
            item.put("replyCount", replies.size());
            item.put("deletable", authUser != null && authUser.userId().equals(toLong(item.get("userid"))));
        }

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("list", list);
        data.put("total", total == null ? 0 : total);
        data.put("currPage", safePage);
        data.put("pageSize", safeLimit);
        data.put("totalPage", total == null || total == 0 ? 0 : (int) Math.ceil(total * 1.0 / safeLimit));
        return R.ok().putValue("data", data);
    }

    private String songSelectSql() {
        return """
                select id,yinlemingcheng,categories,quyu,shipinfengmian,yinleshipin,geci,jianjie,chuangzuobeijing,
                       yonghuzhanghao,yonghuxingming,thumbsupnum,crazilynum,clicknum,clicktime,fabushijian,addtime,
                       copyright_statement,license_type,license_expire_time,audit_status,original_claim,
                       (
                           coalesce(clicknum, 0) * 1
                           + coalesce(thumbsupnum, 0) * 3
                           + (
                               select count(*) * 5
                               from interactions si
                               where si.refid = songs.id and si.tablename = 'songs' and si.type = '1'
                           )
                           + (
                               select count(*) * 2
                               from comments sc
                               where sc.refid = songs.id
                           )
                       ) as recommendScore
                from songs
                """;
    }

    private QueryParts buildSongWhere(String keyword, String category, String area) {
        StringBuilder where = new StringBuilder(" where 1=1 ");
        List<Object> params = new ArrayList<>();
        where.append(" and coalesce(audit_status, 'approved') = 'approved' ");

        if (hasText(keyword)) {
            where.append("""
                    and (
                        yinlemingcheng like ?
                        or jianjie like ?
                        or yonghuxingming like ?
                        or yonghuzhanghao like ?
                    )
                    """);
            String like = "%" + keyword.trim() + "%";
            params.add(like);
            params.add(like);
            params.add(like);
            params.add(like);
        }
        if (hasText(category)) {
            where.append(" and categories = ? ");
            params.add(category.trim());
        }
        if (hasText(area)) {
            where.append(" and quyu = ? ");
            params.add(area.trim());
        }
        return new QueryParts(where.toString(), params);
    }

    private String resolveSort(String sort) {
        if ("latest".equalsIgnoreCase(sort)) {
            return "addtime desc, id desc";
        }
        if ("recommend".equalsIgnoreCase(sort)) {
            return "recommendScore desc, id desc";
        }
        return "clicknum desc, thumbsupnum desc, id desc";
    }

    private boolean hasText(String value) {
        return value != null && !value.trim().isEmpty();
    }

    private Long toLong(Object value) {
        if (value instanceof Number number) {
            return number.longValue();
        }
        if (value == null) {
            return 0L;
        }
        return Long.parseLong(String.valueOf(value));
    }

    private void ensureCommentTables() {
        jdbcTemplate.execute("""
                create table if not exists comment_likes (
                    id bigint not null auto_increment primary key,
                    comment_id bigint not null,
                    user_id bigint not null,
                    addtime timestamp not null default current_timestamp,
                    unique key uk_comment_like (comment_id, user_id)
                )
                """);
        jdbcTemplate.execute("""
                create table if not exists comment_replies (
                    id bigint not null auto_increment primary key,
                    comment_id bigint not null,
                    song_id bigint not null,
                    user_id bigint not null,
                    nickname varchar(200) null,
                    content longtext not null,
                    addtime timestamp not null default current_timestamp
                )
                """);
    }

    private record QueryParts(String where, List<Object> params) {
    }
}
