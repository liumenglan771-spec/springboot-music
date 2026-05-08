package com.jlwl.springbooton398v4.modules.comments.controller;

import com.jlwl.springbooton398v4.common.auth.AuthUser;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.db.LegacyCrudService;
import com.jlwl.springbooton398v4.common.db.ModuleRegistry;
import com.jlwl.springbooton398v4.common.legacy.R;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/comments")
public class CommentsController extends com.jlwl.springbooton398v4.modules.common.controller.AbstractCrudController {

    private final JdbcTemplate jdbcTemplate;

    public CommentsController(LegacyCrudService legacyCrudService, ModuleRegistry moduleRegistry, JdbcTemplate jdbcTemplate) {
        super(moduleRegistry.getRequired("comments"), legacyCrudService);
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    @GetMapping("/page")
    public R page(@RequestParam Map<String, Object> params, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadCollection(authUser)) {
            return forbidden();
        }

        int page = parseInt(params.get("page"), 1);
        int limit = parseInt(params.get("limit"), 10);
        List<Object> values = new ArrayList<>();
        String where = buildWhere(params, values);

        Long total = jdbcTemplate.queryForObject(
                "select count(*) from comments c" + where,
                Long.class,
                values.toArray()
        );

        List<Object> pageValues = new ArrayList<>(values);
        pageValues.add(limit);
        pageValues.add(Math.max(page - 1, 0) * limit);
        List<Map<String, Object>> list = jdbcTemplate.queryForList("""
                select c.id,
                       c.refid,
                       c.userid,
                       c.nickname,
                       c.content,
                       c.reply,
                       c.addtime,
                       date_format(c.addtime, '%Y-%m-%d %H:%i:%s') as commentTime,
                       y.yinlemingcheng,
                       y.yinlemingcheng as songTitle,
                       y.yonghuxingming,
                       y.yonghuxingming as songOwnerName,
                       y.yonghuzhanghao,
                       y.yonghuzhanghao as songOwnerAccount,
                       (
                         select count(*)
                         from comment_replies cr
                         where cr.comment_id = c.id
                       ) as userReplyCount
                from comments c
                left join songs y on y.id = c.refid
                """ + where + """
                order by c.id desc
                limit ? offset ?
                """, pageValues.toArray());

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("total", total == null ? 0 : total);
        data.put("pageSize", limit);
        data.put("totalPage", total == null || total == 0 ? 0 : (int) Math.ceil(total * 1.0 / limit));
        data.put("currPage", page);
        data.put("list", list);
        return R.ok().putValue("data", data);
    }

    @Override
    @GetMapping("/info/{id}")
    public R info(@PathVariable Object id, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadRecord(authUser, id)) {
            return forbidden();
        }
        return R.ok().putValue("data", readCommentDetail(id));
    }

    @Override
    @GetMapping("/detail/{id}")
    public R detail(@PathVariable Object id, HttpServletRequest request) {
        AuthUser authUser = RequestAuthHolder.getRequiredUser(request);
        if (!canReadRecord(authUser, id)) {
            return forbidden();
        }
        return R.ok().putValue("data", readCommentDetail(id));
    }

    private Map<String, Object> readCommentDetail(Object id) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                select c.id,
                       c.refid,
                       c.userid,
                       c.nickname,
                       c.content,
                       c.reply,
                       c.addtime,
                       date_format(c.addtime, '%Y-%m-%d %H:%i:%s') as commentTime,
                       y.yinlemingcheng,
                       y.yinlemingcheng as songTitle,
                       y.yonghuxingming,
                       y.yonghuxingming as songOwnerName,
                       y.yonghuzhanghao,
                       y.yonghuzhanghao as songOwnerAccount,
                       (
                         select count(*)
                         from comment_replies cr
                         where cr.comment_id = c.id
                       ) as userReplyCount
                from comments c
                left join songs y on y.id = c.refid
                where c.id = ?
                limit 1
                """, id);
        if (rows.isEmpty()) {
            return null;
        }
        Map<String, Object> detail = rows.getFirst();
        detail.put("userReplies", readUserReplies(id));
        return detail;
    }

    private List<Map<String, Object>> readUserReplies(Object commentId) {
        return jdbcTemplate.queryForList("""
                select id,
                       comment_id as commentId,
                       song_id as songId,
                       user_id as userid,
                       nickname,
                       content,
                       addtime,
                       date_format(addtime, '%Y-%m-%d %H:%i:%s') as replyTime
                from comment_replies
                where comment_id = ?
                order by addtime asc, id asc
                """, commentId);
    }

    private String buildWhere(Map<String, Object> params, List<Object> values) {
        StringBuilder where = new StringBuilder(" where 1=1");

        Object id = params.get("id");
        if (!isBlank(id)) {
            where.append(" and c.id = ?");
            values.add(id);
        }

        Object refid = params.get("refid");
        if (!isBlank(refid)) {
            where.append(" and c.refid = ?");
            values.add(refid);
        }

        Object nickname = params.get("nickname");
        if (!isBlank(nickname)) {
            where.append(" and c.nickname like ?");
            values.add(likeValue(nickname));
        }

        Object content = params.get("content");
        if (!isBlank(content)) {
            where.append(" and c.content like ?");
            values.add(likeValue(content));
        }

        String replyStatus = firstNonBlank(params.get("replyStatus"));
        if ("replied".equalsIgnoreCase(replyStatus)) {
            where.append(" and coalesce(nullif(trim(c.reply), ''), '') <> ''");
        } else if ("unreplied".equalsIgnoreCase(replyStatus)) {
            where.append(" and coalesce(nullif(trim(c.reply), ''), '') = ''");
        }

        return where.toString();
    }

    private Object likeValue(Object value) {
        String text = firstNonBlank(value);
        return text.contains("%") || text.contains("_") ? text : "%" + text + "%";
    }

    private int parseInt(Object value, int fallback) {
        if (value instanceof Number number) {
            return Math.max(number.intValue(), 1);
        }
        if (isBlank(value)) {
            return fallback;
        }
        try {
            return Math.max(Integer.parseInt(String.valueOf(value)), 1);
        } catch (NumberFormatException ignored) {
            return fallback;
        }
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
}
