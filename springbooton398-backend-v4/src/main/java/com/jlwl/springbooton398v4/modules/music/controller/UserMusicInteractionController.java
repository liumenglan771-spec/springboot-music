package com.jlwl.springbooton398v4.modules.music.controller;

import com.jlwl.springbooton398v4.common.auth.AuthUser;
import com.jlwl.springbooton398v4.common.auth.RequestAuthHolder;
import com.jlwl.springbooton398v4.common.legacy.R;
import com.jlwl.springbooton398v4.modules.music.service.SongGovernanceService;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.sql.Date;
import java.sql.Timestamp;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

@RestController
@RequestMapping("/api/user/music")
public class UserMusicInteractionController {

    private static final String SONG_TABLE = "songs";
    private static final String FAVORITE_TYPE = "1";
    private static final String LIKE_TYPE = "21";
    private static final int MAX_COMMENT_LENGTH = 500;
    private static final int MAX_REPORT_LENGTH = 500;

    private final JdbcTemplate jdbcTemplate;
    private final SongGovernanceService songGovernanceService;

    public UserMusicInteractionController(JdbcTemplate jdbcTemplate, SongGovernanceService songGovernanceService) {
        this.jdbcTemplate = jdbcTemplate;
        this.songGovernanceService = songGovernanceService;
    }

    @PostMapping("/songs/{id}/favorite")
    public R toggleFavorite(@PathVariable Long id, HttpServletRequest request) {
        AuthUser user = RequestAuthHolder.getRequiredUser(request);

        List<Map<String, Object>> exists = jdbcTemplate.queryForList("""
                select id from interactions
                where userid = ? and refid = ? and tablename = ? and type = ?
                limit 1
                """, user.userId(), id, SONG_TABLE, FAVORITE_TYPE);

        if (!exists.isEmpty()) {
            Number favoriteId = (Number) exists.getFirst().get("id");
            jdbcTemplate.update("delete from interactions where id = ?", favoriteId.longValue());
            return R.ok().putValue("data", Map.of("favorited", false));
        }

        List<Map<String, Object>> songs = jdbcTemplate.queryForList("""
                select yinlemingcheng, shipinfengmian
                from songs
                where id = ?
                limit 1
                """, id);
        if (songs.isEmpty()) {
            return R.error("song not found");
        }
        Map<String, Object> song = songs.getFirst();

        jdbcTemplate.update("""
                        insert into interactions(userid, refid, tablename, name, picture, type, addtime)
                        values(?, ?, ?, ?, ?, ?, now())
                        """,
                user.userId(),
                id,
                SONG_TABLE,
                song.get("yinlemingcheng"),
                song.get("shipinfengmian"),
                FAVORITE_TYPE
        );
        return R.ok().putValue("data", Map.of("favorited", true));
    }

    @PostMapping("/songs/{id}/comment")
    public R createComment(@PathVariable Long id, @RequestBody Map<String, Object> payload, HttpServletRequest request) {
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        String content = sanitizeUserText(payload.get("content"), MAX_COMMENT_LENGTH);
        if (content.isEmpty()) {
            return R.error("comment content is required");
        }

        Map<String, Object> profile = fetchUserProfile(user);
        String displayName = trim(profile.getOrDefault("yonghuxingming", user.username()));

        jdbcTemplate.update("""
                        insert into comments(refid, userid, nickname, content, reply, addtime)
                        values(?, ?, ?, ?, null, now())
                        """,
                id,
                user.userId(),
                displayName,
                content
        );
        return R.ok("comment created");
    }

    @PostMapping("/comments/{id}/like")
    public R toggleCommentLike(@PathVariable Long id, HttpServletRequest request) {
        ensureCommentTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> commentRows = jdbcTemplate.queryForList("""
                select id
                from comments
                where id = ?
                limit 1
                """, id);
        if (commentRows.isEmpty()) {
            return R.error("comment not found");
        }

        List<Map<String, Object>> likedRows = jdbcTemplate.queryForList("""
                select id
                from comment_likes
                where comment_id = ? and user_id = ?
                limit 1
                """, id, user.userId());

        boolean liked;
        if (likedRows.isEmpty()) {
            jdbcTemplate.update("""
                    insert into comment_likes(comment_id, user_id, addtime)
                    values (?, ?, now())
                    """, id, user.userId());
            liked = true;
        } else {
            jdbcTemplate.update("""
                    delete from comment_likes
                    where comment_id = ? and user_id = ?
                    """, id, user.userId());
            liked = false;
        }

        Long likeCount = jdbcTemplate.queryForObject(
                "select count(*) from comment_likes where comment_id = ?",
                Long.class,
                id
        );
        return R.ok().putValue("data", Map.of(
                "liked", liked,
                "likeCount", likeCount == null ? 0L : likeCount
        ));
    }

    @PostMapping("/comments/{id}/reply")
    public R replyComment(@PathVariable Long id, @RequestBody Map<String, Object> payload, HttpServletRequest request) {
        ensureCommentTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        String content = sanitizeUserText(payload.get("content"), MAX_COMMENT_LENGTH);
        if (content.isEmpty()) {
            return R.error("reply content is required");
        }

        List<Map<String, Object>> commentRows = jdbcTemplate.queryForList("""
                select refid
                from comments
                where id = ?
                limit 1
                """, id);
        if (commentRows.isEmpty()) {
            return R.error("comment not found");
        }
        Long songId = ((Number) commentRows.getFirst().get("refid")).longValue();

        Map<String, Object> profile = fetchUserProfile(user);
        String displayName = trim(profile.getOrDefault("yonghuxingming", user.username()));

        jdbcTemplate.update("""
                insert into comment_replies(comment_id, song_id, user_id, nickname, content, addtime)
                values (?, ?, ?, ?, ?, now())
                """, id, songId, user.userId(), displayName, content);
        return R.ok("reply created");
    }

    @PostMapping("/comments/{id}/delete")
    public R deleteComment(@PathVariable Long id, HttpServletRequest request) {
        ensureCommentTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                select id
                from comments
                where id = ? and userid = ?
                limit 1
                """, id, user.userId());
        if (rows.isEmpty()) {
            return R.error("comment not found");
        }

        jdbcTemplate.update("delete from comment_likes where comment_id = ?", id);
        jdbcTemplate.update("delete from comment_replies where comment_id = ?", id);
        jdbcTemplate.update("delete from comments where id = ?", id);
        return R.ok("comment deleted");
    }

    @PostMapping("/comments/{id}/report")
    public R reportComment(@PathVariable Long id, @RequestBody Map<String, Object> payload, HttpServletRequest request) {
        ensureCommentTables();
        ensureReportTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        String reason = sanitizeUserText(payload.get("reason"), MAX_REPORT_LENGTH);
        if (reason.isEmpty()) {
            return R.error("report reason is required");
        }

        List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                select c.id,
                       c.refid,
                       c.userid,
                       c.nickname,
                       c.content,
                       y.yinlemingcheng,
                       y.fabushijian,
                       yh.yonghuzhanghao,
                       yh.yonghuxingming
                from comments c
                join songs y on y.id = c.refid
                left join users yh on yh.id = c.userid
                where c.id = ?
                limit 1
                """, id);
        if (rows.isEmpty()) {
            return R.error("comment not found");
        }

        Map<String, Object> comment = rows.getFirst();
        Long commentOwnerId = toLong(comment.get("userid"));
        if (commentOwnerId > 0 && commentOwnerId.equals(user.userId())) {
            return R.error("cannot report your own comment");
        }

        jdbcTemplate.update("""
                insert into comment_reports(comment_id, song_id, comment_user_id, reporter_id, nickname, reason, content, addtime)
                values (?, ?, ?, ?, ?, ?, ?, now())
                """,
                id,
                comment.get("refid"),
                comment.get("userid"),
                user.userId(),
                comment.get("nickname"),
                reason,
                comment.get("content")
        );
        jdbcTemplate.update("""
                insert into reports(
                    yinlemingcheng, fabushijian, shipinjianjie, yonghuzhanghao, yonghuxingming,
                    jubaoyuanyin, liyou, sfsh, shhf, thumbsupnum, crazilynum, clicknum,
                    userid, reporterid, reporttype, songid, commentid, addtime
                ) values (?, ?, ?, ?, ?, ?, ?, 'pending', '', 0, 0, 0, ?, ?, 'comment', ?, ?, now())
                """,
                comment.get("yinlemingcheng"),
                comment.get("fabushijian"),
                comment.get("content"),
                comment.get("yonghuzhanghao"),
                firstNonBlank(comment.get("yonghuxingming"), comment.get("nickname")),
                reason,
                reason,
                commentOwnerId > 0 ? commentOwnerId : null,
                user.userId(),
                comment.get("refid"),
                id
        );
        return R.ok("comment reported");
    }

    @PostMapping("/songs/{id}/report")
    public R reportSong(@PathVariable Long id, @RequestBody Map<String, Object> payload, HttpServletRequest request) {
        ensureReportTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        String reason = sanitizeUserText(payload.get("reason"), MAX_REPORT_LENGTH);
        String detail = sanitizeUserText(payload.get("detail"), MAX_REPORT_LENGTH);
        if (reason.isEmpty()) {
            return R.error("report reason is required");
        }

        List<Map<String, Object>> songs = jdbcTemplate.queryForList("""
                select yinlemingcheng, fabushijian, jianjie, yonghuzhanghao, yonghuxingming, userid
                from songs
                where id = ?
                limit 1
                """, id);
        if (songs.isEmpty()) {
            return R.error("song not found");
        }
        Map<String, Object> song = songs.getFirst();

        Long ownerUserId = toLong(song.get("userid"));
        if (ownerUserId > 0 && ownerUserId.equals(user.userId())) {
            return R.error("cannot report your own song");
        }
        String reportDetail = detail.isEmpty() ? reason : detail;

        jdbcTemplate.update("""
                        insert into reports(
                            yinlemingcheng, fabushijian, shipinjianjie, yonghuzhanghao, yonghuxingming,
                            jubaoyuanyin, liyou, sfsh, shhf, thumbsupnum, crazilynum, clicknum,
                            userid, reporterid, reporttype, songid, commentid, addtime
                        ) values (?, ?, ?, ?, ?, ?, ?, 'pending', '', 0, 0, 0, ?, ?, 'song', ?, null, now())
                        """,
                song.get("yinlemingcheng"),
                song.get("fabushijian"),
                song.get("jianjie"),
                song.get("yonghuzhanghao"),
                song.get("yonghuxingming"),
                reason,
                reportDetail,
                ownerUserId > 0 ? ownerUserId : null,
                user.userId(),
                id
        );
        return R.ok("report submitted");
    }

    @GetMapping("/favorites")
    public R myFavorites(HttpServletRequest request) {
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> list = jdbcTemplate.queryForList("""
                select s.id as favoriteId, s.refid as songId, s.name, s.picture, s.addtime
                from interactions s
                where s.userid = ? and s.tablename = ? and s.type = ?
                order by s.id desc
                """, user.userId(), SONG_TABLE, FAVORITE_TYPE);
        return R.ok().putValue("data", list);
    }

    @GetMapping("/favorites/songs")
    public R myFavoriteSongs(HttpServletRequest request) {
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> list = jdbcTemplate.queryForList("""
                select s.id as favoriteId,
                       s.addtime as favoriteAddtime,
                       y.id,
                       y.yinlemingcheng,
                       y.categories,
                       y.quyu,
                       y.shipinfengmian,
                       y.yinleshipin,
                       y.geci,
                       y.jianjie,
                       y.chuangzuobeijing,
                       y.yonghuzhanghao,
                       y.yonghuxingming,
                       y.thumbsupnum,
                       y.crazilynum,
                       y.clicknum,
                       y.clicktime,
                       y.fabushijian,
                       y.addtime
                from interactions s
                join songs y on y.id = s.refid
                where s.userid = ? and s.tablename = ? and s.type = ?
                order by s.id desc
                """, user.userId(), SONG_TABLE, FAVORITE_TYPE);
        return R.ok().putValue("data", list);
    }

    @GetMapping("/my-songs")
    public R mySongs(HttpServletRequest request) {
        songGovernanceService.ensureSongGovernanceColumns();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> list = jdbcTemplate.queryForList("""
                select y.id,
                       y.yinlemingcheng,
                       y.categories,
                       y.quyu,
                       y.shipinfengmian,
                       y.yinleshipin,
                       y.geci,
                       y.jianjie,
                       y.chuangzuobeijing,
                       coalesce(nullif(yh.yonghuzhanghao, ''), y.yonghuzhanghao) as yonghuzhanghao,
                       coalesce(nullif(yh.yonghuxingming, ''), nullif(y.yonghuxingming, ''), y.yonghuzhanghao) as yonghuxingming,
                       y.thumbsupnum,
                       y.crazilynum,
                       y.clicknum,
                       y.clicktime,
                       y.fabushijian,
                       y.addtime,
                       y.userid,
                       y.copyright_statement,
                       y.license_type,
                       y.license_expire_time,
                       y.audit_status,
                       y.original_claim
                from songs y
                left join users yh on yh.id = y.userid
                where y.userid = ?
                order by y.id desc
                """, user.userId());
        return R.ok().putValue("data", list);
    }

    @PostMapping("/my-songs")
    public R createMySong(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        songGovernanceService.ensureSongGovernanceColumns();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        SongPayload songPayload = buildSongPayload(payload);
        if (!songPayload.isValid()) {
            return R.error("song title, category and file are required");
        }

        Map<String, Object> profile = fetchUserProfile(user);
        String username = trim(profile.getOrDefault("yonghuzhanghao", user.username()));
        String displayName = trim(profile.getOrDefault("yonghuxingming", user.username()));

        jdbcTemplate.update("""
                        insert into songs(
                            categories,yinlemingcheng,yinleshipin,quyu,shipinfengmian,fabushijian,geci,jianjie,
                            chuangzuobeijing,yonghuzhanghao,yonghuxingming,thumbsupnum,crazilynum,clicktime,clicknum,userid,addtime,
                            copyright_statement,license_type,license_expire_time,audit_status,original_claim
                        ) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, null, 0, ?, now(), ?, ?, ?, ?, ?)
                        """,
                songPayload.category(),
                songPayload.title(),
                songPayload.songFile(),
                songPayload.area(),
                songPayload.cover(),
                songPayload.publishDate(),
                songPayload.lyric(),
                songPayload.intro(),
                songPayload.story(),
                username,
                displayName,
                user.userId(),
                songPayload.copyrightStatement(),
                songPayload.licenseType(),
                songPayload.licenseExpireTime(),
                "pending",
                songPayload.originalClaim()
        );
        return R.ok("song created");
    }

    @PostMapping("/my-songs/{id}/update")
    public R updateMySong(@PathVariable Long id, @RequestBody Map<String, Object> payload, HttpServletRequest request) {
        songGovernanceService.ensureSongGovernanceColumns();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        if (!ownsSong(id, user.userId())) {
            return R.error("song not found");
        }

        SongPayload songPayload = buildSongPayload(payload);
        if (!songPayload.isValid()) {
            return R.error("song title, category and file are required");
        }

        jdbcTemplate.update("""
                        update songs
                        set categories = ?,
                            yinlemingcheng = ?,
                            yinleshipin = ?,
                            quyu = ?,
                            shipinfengmian = ?,
                            fabushijian = ?,
                            geci = ?,
                            jianjie = ?,
                            chuangzuobeijing = ?,
                            copyright_statement = ?,
                            license_type = ?,
                            license_expire_time = ?,
                            original_claim = ?,
                            audit_status = 'pending'
                        where id = ? and userid = ?
                        """,
                songPayload.category(),
                songPayload.title(),
                songPayload.songFile(),
                songPayload.area(),
                songPayload.cover(),
                songPayload.publishDate(),
                songPayload.lyric(),
                songPayload.intro(),
                songPayload.story(),
                songPayload.copyrightStatement(),
                songPayload.licenseType(),
                songPayload.licenseExpireTime(),
                songPayload.originalClaim(),
                id,
                user.userId()
        );
        return R.ok("song updated");
    }

    @PostMapping("/my-songs/{id}/delete")
    public R deleteMySong(@PathVariable Long id, HttpServletRequest request) {
        ensureReportTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        if (!ownsSong(id, user.userId())) {
            return R.error("song not found");
        }

        jdbcTemplate.update("delete from comment_reports where song_id = ?", id);
        jdbcTemplate.update("delete from reports where songid = ?", id);
        jdbcTemplate.update("""
                delete from comment_likes
                where comment_id in (
                    select id from comments where refid = ?
                )
                """, id);
        jdbcTemplate.update("""
                delete from comment_replies
                where song_id = ?
                   or comment_id in (
                       select id from comments where refid = ?
                   )
                """, id, id);
        jdbcTemplate.update("delete from comments where refid = ?", id);
        jdbcTemplate.update("delete from interactions where refid = ? and tablename = ?", id, SONG_TABLE);
        jdbcTemplate.update("delete from songs where id = ?", id);
        return R.ok("song deleted");
    }

    @GetMapping("/my-reports")
    public R myReports(HttpServletRequest request) {
        ensureReportTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> list = jdbcTemplate.queryForList("""
                select id,
                       coalesce(nullif(reporttype, ''), 'song') as reporttype,
                       songid,
                       commentid,
                       yinlemingcheng,
                       fabushijian,
                       shipinjianjie,
                       jubaoyuanyin,
                       liyou,
                       sfsh,
                       shhf,
                       thumbsupnum,
                       crazilynum,
                       clicknum,
                       userid,
                       addtime
                from reports
                where reporterid = ?
                order by id desc
                """, user.userId());
        return R.ok().putValue("data", list);
    }

    @GetMapping("/notifications")
    public R notifications(HttpServletRequest request) {
        ensureCommentTables();
        ensureReportTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> notifications = new ArrayList<>();

        notifications.addAll(jdbcTemplate.queryForList("""
                select 'comment_song' as type,
                       c.id as sourceId,
                       c.addtime,
                       c.nickname as actor,
                       c.content,
                       y.id as songId,
                       y.yinlemingcheng as songName
                from comments c
                join songs y on y.id = c.refid
                where y.userid = ? and c.userid <> ?
                """, user.userId(), user.userId()));

        notifications.addAll(jdbcTemplate.queryForList("""
                select 'like_song' as type,
                       s.id as sourceId,
                       s.addtime,
                       coalesce(yh.yonghuxingming, yh.yonghuzhanghao, concat('User ', s.userid)) as actor,
                       y.yinlemingcheng as songName,
                       y.id as songId
                from interactions s
                join songs y on y.id = s.refid
                left join users yh on yh.id = s.userid
                where y.userid = ? and s.userid <> ? and s.tablename = ? and s.type = ?
                """, user.userId(), user.userId(), SONG_TABLE, LIKE_TYPE));

        notifications.addAll(jdbcTemplate.queryForList("""
                select 'favorite_song' as type,
                       s.id as sourceId,
                       s.addtime,
                       coalesce(yh.yonghuxingming, yh.yonghuzhanghao, concat('User ', s.userid)) as actor,
                       y.yinlemingcheng as songName,
                       y.id as songId
                from interactions s
                join songs y on y.id = s.refid
                left join users yh on yh.id = s.userid
                where y.userid = ? and s.userid <> ? and s.tablename = ? and s.type = ?
                """, user.userId(), user.userId(), SONG_TABLE, FAVORITE_TYPE));

        notifications.addAll(jdbcTemplate.queryForList("""
                select 'like_comment' as type,
                       l.id as sourceId,
                       l.addtime,
                       coalesce(yh.yonghuxingming, yh.yonghuzhanghao, concat('User ', l.user_id)) as actor,
                       c.content as targetContent,
                       y.id as songId,
                       y.yinlemingcheng as songName
                from comment_likes l
                join comments c on c.id = l.comment_id
                join songs y on y.id = c.refid
                left join users yh on yh.id = l.user_id
                where c.userid = ? and l.user_id <> ?
                """, user.userId(), user.userId()));

        notifications.addAll(jdbcTemplate.queryForList("""
                select 'reply_comment' as type,
                       r.id as sourceId,
                       r.addtime,
                       coalesce(r.nickname, concat('User ', r.user_id)) as actor,
                       r.content,
                       c.content as targetContent,
                       y.id as songId,
                       y.yinlemingcheng as songName
                from comment_replies r
                join comments c on c.id = r.comment_id
                join songs y on y.id = r.song_id
                where c.userid = ? and r.user_id <> ?
                """, user.userId(), user.userId()));

        notifications.addAll(jdbcTemplate.queryForList("""
                select 'report_song' as type,
                       j.id as sourceId,
                       j.addtime,
                       'Anonymous user' as actor,
                       j.jubaoyuanyin as reason,
                       j.yinlemingcheng as songName,
                       j.songid as songId
                from reports j
                where j.userid = ?
                  and j.reporterid is not null
                  and j.reporterid <> ?
                  and coalesce(nullif(j.reporttype, ''), 'song') = 'song'
                """, user.userId(), user.userId()));

        notifications.addAll(jdbcTemplate.queryForList("""
                select 'report_comment' as type,
                       j.id as sourceId,
                       j.addtime,
                       'Anonymous user' as actor,
                       j.jubaoyuanyin as reason,
                       j.shipinjianjie as targetContent,
                       j.yinlemingcheng as songName,
                       j.songid as songId
                from reports j
                where j.userid = ?
                  and j.reporterid is not null
                  and j.reporterid <> ?
                  and j.reporttype = 'comment'
                """, user.userId(), user.userId()));

        notifications.sort(Comparator.comparing(
                item -> (Timestamp) item.getOrDefault("addtime", new Timestamp(0L)),
                Comparator.reverseOrder()
        ));

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("count", notifications.size());
        data.put("list", notifications.stream().limit(100).toList());
        return R.ok().putValue("data", data);
    }

    @GetMapping("/notifications/read-state")
    public R notificationReadState(HttpServletRequest request) {
        ensureNotificationTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                select notification_key
                from notice_reads
                where user_id = ?
                """, user.userId());
        Set<String> keys = new HashSet<>();
        for (Map<String, Object> row : rows) {
            keys.add(trim(row.get("notification_key")));
        }
        return R.ok().putValue("data", Map.of("keys", keys));
    }

    @PostMapping("/notifications/read")
    public R markNotificationRead(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        ensureNotificationTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        String notificationKey = trim(payload.get("notificationKey"));
        if (notificationKey.isEmpty()) {
            return R.error("notificationKey is required");
        }
        jdbcTemplate.update("""
                insert into notice_reads(user_id, notification_key, addtime)
                values (?, ?, now())
                on duplicate key update addtime = values(addtime)
                """, user.userId(), notificationKey);
        return R.ok("notification marked as read");
    }

    @PostMapping("/notifications/read-all")
    public R markAllNotificationsRead(@RequestBody Map<String, Object> payload, HttpServletRequest request) {
        ensureNotificationTables();
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        Object rawKeys = payload.get("notificationKeys");
        if (!(rawKeys instanceof List<?> keys) || keys.isEmpty()) {
            return R.ok("nothing to mark");
        }
        for (Object key : keys) {
            String notificationKey = trim(key);
            if (notificationKey.isEmpty()) {
                continue;
            }
            jdbcTemplate.update("""
                    insert into notice_reads(user_id, notification_key, addtime)
                    values (?, ?, now())
                    on duplicate key update addtime = values(addtime)
                    """, user.userId(), notificationKey);
        }
        return R.ok("notifications marked as read");
    }

    @PostMapping("/songs/{id}/like")
    public R toggleLike(@PathVariable Long id, HttpServletRequest request) {
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> songs = jdbcTemplate.queryForList("""
                select yinlemingcheng, shipinfengmian
                from songs
                where id = ?
                limit 1
                """, id);
        if (songs.isEmpty()) {
            return R.error("song not found");
        }
        Map<String, Object> song = songs.getFirst();

        List<Map<String, Object>> likedRows = jdbcTemplate.queryForList("""
                select id from interactions
                where userid = ? and refid = ? and tablename = ? and type = ?
                """, user.userId(), id, SONG_TABLE, LIKE_TYPE);

        boolean liked;
        if (likedRows.isEmpty()) {
            jdbcTemplate.update("""
                            insert into interactions(userid, refid, tablename, name, picture, type, addtime)
                            values(?, ?, ?, ?, ?, ?, now())
                            """,
                    user.userId(),
                    id,
                    SONG_TABLE,
                    song.get("yinlemingcheng"),
                    song.get("shipinfengmian"),
                    LIKE_TYPE
            );
            liked = true;
        } else {
            jdbcTemplate.update("""
                    delete from interactions
                    where userid = ? and refid = ? and tablename = ? and type = ?
                    """, user.userId(), id, SONG_TABLE, LIKE_TYPE);
            liked = false;
        }

        long likeCount = syncLikeCount(id);
        return R.ok().putValue("data", Map.of("liked", liked, "likeCount", likeCount));
    }

    @GetMapping("/songs/{id}/state")
    public R songState(@PathVariable Long id, HttpServletRequest request) {
        AuthUser user = RequestAuthHolder.getRequiredUser(request);
        List<Map<String, Object>> favoriteRows = jdbcTemplate.queryForList("""
                select id from interactions
                where userid = ? and refid = ? and tablename = ? and type = ?
                limit 1
                """, user.userId(), id, SONG_TABLE, FAVORITE_TYPE);
        List<Map<String, Object>> likeRows = jdbcTemplate.queryForList("""
                select id from interactions
                where userid = ? and refid = ? and tablename = ? and type = ?
                limit 1
                """, user.userId(), id, SONG_TABLE, LIKE_TYPE);
        Long likeCount = jdbcTemplate.queryForObject(
                "select ifnull(thumbsupnum,0) from songs where id = ?",
                Long.class,
                id
        );

        Map<String, Object> data = new LinkedHashMap<>();
        data.put("favorited", !favoriteRows.isEmpty());
        data.put("liked", !likeRows.isEmpty());
        data.put("likeCount", likeCount == null ? 0L : likeCount);
        data.put("checkedAt", new Timestamp(System.currentTimeMillis()));
        return R.ok().putValue("data", data);
    }

    private long syncLikeCount(Long songId) {
        Long count = jdbcTemplate.queryForObject("""
                select count(*) from interactions
                where refid = ? and tablename = ? and type = ?
                """, Long.class, songId, SONG_TABLE, LIKE_TYPE);
        long safeCount = count == null ? 0L : count;
        jdbcTemplate.update("update songs set thumbsupnum = ? where id = ?", safeCount, songId);
        return safeCount;
    }

    private boolean ownsSong(Long songId, Long userId) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                select id from songs
                where id = ? and userid = ?
                limit 1
                """, songId, userId);
        return !rows.isEmpty();
    }

    private Map<String, Object> fetchUserProfile(AuthUser user) {
        List<Map<String, Object>> rows = jdbcTemplate.queryForList("""
                select yonghuzhanghao, yonghuxingming
                from users
                where id = ?
                limit 1
                """, user.userId());
        return rows.isEmpty() ? Map.of() : rows.getFirst();
    }

    private void ensureReportTables() {
        ensureCommentTables();
        songGovernanceService.ensureSongGovernanceColumns();
        ensureColumnExists("reports", "reporterid",
                "alter table reports add column reporterid bigint(20) default null comment '涓炬姤浜篿d'");
        ensureColumnExists("reports", "reporttype",
                "alter table reports add column reporttype varchar(50) default 'song' comment '涓炬姤瀵硅薄绫诲瀷'");
        ensureColumnExists("reports", "songid",
                "alter table reports add column songid bigint(20) default null comment '浣滃搧id'");
        ensureColumnExists("reports", "commentid",
                "alter table reports add column commentid bigint(20) default null comment '璇勮id'");

        jdbcTemplate.update("update reports set reporttype = 'song' where reporttype is null or reporttype = ''");
        jdbcTemplate.update("""
                update reports j
                left join songs y
                  on y.yinlemingcheng = j.yinlemingcheng
                 and coalesce(y.yonghuzhanghao, '') = coalesce(j.yonghuzhanghao, '')
                 and coalesce(y.yonghuxingming, '') = coalesce(j.yonghuxingming, '')
                set j.songid = y.id
                where coalesce(j.reporttype, 'song') = 'song'
                  and j.songid is null
                """);
        jdbcTemplate.update("""
                update reports j
                join users reporter
                  on coalesce(reporter.yonghuzhanghao, '') = coalesce(j.yonghuzhanghao, '')
                 and coalesce(reporter.yonghuxingming, '') = coalesce(j.yonghuxingming, '')
                set j.reporterid = reporter.id
                where j.reporterid is null
                  and j.userid is not null
                  and reporter.id <> j.userid
                """);
        jdbcTemplate.update("update reports set reporterid = userid where reporterid is null and reporttype = 'song'");

        jdbcTemplate.update("""
                insert into reports(
                    yinlemingcheng, fabushijian, shipinjianjie, yonghuzhanghao, yonghuxingming,
                    jubaoyuanyin, liyou, sfsh, shhf, thumbsupnum, crazilynum, clicknum,
                    userid, reporterid, reporttype, songid, commentid, addtime
                )
                select y.yinlemingcheng,
                       y.fabushijian,
                       c.content,
                       yh.yonghuzhanghao,
                       coalesce(yh.yonghuxingming, c.nickname),
                       m.reason,
                       m.reason,
                       'pending',
                       '',
                       0,
                       0,
                       0,
                       m.comment_user_id,
                       m.reporter_id,
                       'comment',
                       m.song_id,
                       m.comment_id,
                       m.addtime
                from comment_reports m
                join comments c on c.id = m.comment_id
                join songs y on y.id = m.song_id
                left join users yh on yh.id = m.comment_user_id
                where not exists (
                    select 1
                    from reports j
                    where j.reporttype = 'comment'
                      and j.commentid = m.comment_id
                      and j.reporterid = m.reporter_id
                      and j.addtime = m.addtime
                )
                """);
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
        jdbcTemplate.execute("""
                create table if not exists comment_reports (
                    id bigint not null auto_increment primary key,
                    comment_id bigint not null,
                    song_id bigint not null,
                    comment_user_id bigint not null,
                    reporter_id bigint not null,
                    nickname varchar(200) null,
                    reason varchar(255) not null,
                    content longtext null,
                    addtime timestamp not null default current_timestamp
                )
                """);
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

    private void ensureNotificationTables() {
        jdbcTemplate.execute("""
                create table if not exists notice_reads (
                    id bigint not null auto_increment primary key,
                    user_id bigint not null,
                    notification_key varchar(255) not null,
                    addtime timestamp not null default current_timestamp,
                    unique key uk_notice_read (user_id, notification_key)
                )
                """);
    }

    private SongPayload buildSongPayload(Map<String, Object> payload) {
        String category = trim(payload.get("categories"));
        String title = trim(payload.get("yinlemingcheng"));
        String songFile = trim(payload.get("yinleshipin"));
        String area = trim(payload.get("quyu"));
        String cover = trim(payload.get("shipinfengmian"));
        String lyric = trim(payload.get("geci"));
        String intro = sanitizeUserText(payload.get("jianjie"), 1000);
        String story = sanitizeRichText(payload.get("chuangzuobeijing"), 4000);
        String publishDateText = trim(payload.get("fabushijian"));
        Date publishDate = publishDateText.isEmpty() ? Date.valueOf(LocalDate.now()) : Date.valueOf(publishDateText);
        String copyrightStatement = sanitizeUserText(payload.get("copyright_statement"), 500);
        String licenseType = normalizeLicenseType(payload.get("license_type"));
        String licenseExpireText = trim(payload.get("license_expire_time"));
        Date licenseExpireTime = licenseExpireText.isEmpty() ? null : Date.valueOf(licenseExpireText);
        String originalClaim = normalizeOriginalClaim(payload.get("original_claim"));

        return new SongPayload(
                category,
                title,
                songFile,
                area.isEmpty() ? "鍐呭湴" : area,
                cover,
                lyric,
                intro,
                story,
                publishDate,
                copyrightStatement,
                licenseType,
                licenseExpireTime,
                originalClaim
        );
    }

    private String trim(Object value) {
        return value == null ? "" : String.valueOf(value).trim();
    }

    private String sanitizeUserText(Object value, int maxLength) {
        String text = trim(value)
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\"", "&quot;")
                .replace("'", "&#39;");
        if (text.length() > maxLength) {
            return text.substring(0, maxLength);
        }
        return text;
    }

    private String sanitizeRichText(Object value, int maxLength) {
        String text = trim(value)
                .replaceAll("(?i)<\\s*script[^>]*>", "&lt;script&gt;")
                .replaceAll("(?i)<\\s*/\\s*script\\s*>", "&lt;/script&gt;")
                .replaceAll("(?i)on\\w+\\s*=", "data-removed=");
        if (text.length() > maxLength) {
            return text.substring(0, maxLength);
        }
        return text;
    }

    private String normalizeLicenseType(Object value) {
        String text = trim(value).toLowerCase();
        return switch (text) {
            case "cc", "authorized", "exclusive", "nonexclusive" -> text;
            default -> "original";
        };
    }

    private String normalizeOriginalClaim(Object value) {
        String text = trim(value).toLowerCase();
        return switch (text) {
            case "cover", "authorized", "unknown" -> text;
            default -> "original";
        };
    }

    private String firstNonBlank(Object... values) {
        for (Object value : values) {
            String text = trim(value);
            if (!text.isEmpty()) {
                return text;
            }
        }
        return "";
    }

    private Long toLong(Object value) {
        if (value instanceof Number number) {
            return number.longValue();
        }
        String text = trim(value);
        if (text.isEmpty()) {
            return 0L;
        }
        return Long.parseLong(text);
    }

    private record SongPayload(
            String category,
            String title,
            String songFile,
            String area,
            String cover,
            String lyric,
            String intro,
            String story,
            Date publishDate,
            String copyrightStatement,
            String licenseType,
            Date licenseExpireTime,
            String originalClaim
    ) {
        private boolean isValid() {
            return !title.isEmpty() && !songFile.isEmpty() && !category.isEmpty();
        }
    }
}
