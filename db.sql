/*
 Navicat Premium Data Transfer

 Source Server         : MySQL
 Source Server Type    : MySQL
 Source Server Version : 50743
 Source Host           : localhost:3306
 Source Schema         : springbooton398

 Target Server Type    : MySQL
 Target Server Version : 50743
 File Encoding         : 65001

 Date: 09/05/2024 19:11:33
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for banners
-- ----------------------------
DROP TABLE IF EXISTS `banners`;
CREATE TABLE `banners` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `name` varchar(100) NOT NULL COMMENT 'banner key',
  `value` varchar(255) DEFAULT NULL COMMENT 'banner asset path',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 4 DEFAULT CHARSET = utf8mb4 COMMENT = 'homepage banners' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of banners
-- ----------------------------
INSERT INTO `banners` (`id`, `name`, `value`) VALUES
(1, 'banner1', 'upload/1715250254354.png'),
(2, 'banner2', 'upload/1715250720265.png');

-- ----------------------------
-- Table structure for comments
-- ----------------------------
DROP TABLE IF EXISTS `comments`;
CREATE TABLE `comments` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  `refid` bigint(20) NOT NULL COMMENT 'song id',
  `userid` bigint(20) NOT NULL COMMENT 'user id',
  `nickname` varchar(200) DEFAULT NULL COMMENT 'nickname',
  `content` longtext NOT NULL COMMENT 'comment content',
  `reply` longtext COMMENT 'admin reply',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_comments_refid` (`refid`),
  KEY `idx_comments_userid` (`userid`)
) ENGINE = InnoDB AUTO_INCREMENT = 1715250635716 DEFAULT CHARSET = utf8mb4 COMMENT = 'song comments' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of comments
-- ----------------------------
INSERT INTO `comments` (`id`, `addtime`, `refid`, `userid`, `nickname`, `content`, `reply`) VALUES
(1715250635715, '2024-05-09 18:30:35', 1715250280876, 16, 'user1', 'Great song', 'Thanks');

-- ----------------------------
-- Table structure for reports
-- ----------------------------
DROP TABLE IF EXISTS `reports`;
CREATE TABLE `reports` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  `yinlemingcheng` varchar(200) DEFAULT NULL COMMENT 'song title',
  `fabushijian` date DEFAULT NULL COMMENT 'publish date',
  `shipinjianjie` longtext COMMENT 'song or comment summary',
  `yonghuzhanghao` varchar(200) DEFAULT NULL COMMENT 'owner account',
  `yonghuxingming` varchar(200) DEFAULT NULL COMMENT 'owner name',
  `jubaoyuanyin` varchar(200) DEFAULT NULL COMMENT 'report reason',
  `liyou` longtext COMMENT 'report detail',
  `sfsh` varchar(200) DEFAULT 'pending' COMMENT 'review status',
  `shhf` longtext COMMENT 'review reply',
  `thumbsupnum` int(11) DEFAULT 0 COMMENT 'like count',
  `crazilynum` int(11) DEFAULT 0 COMMENT 'dislike count',
  `clicknum` int(11) DEFAULT 0 COMMENT 'view count',
  `userid` bigint(20) DEFAULT NULL COMMENT 'reported user id',
  `reporterid` bigint(20) DEFAULT NULL COMMENT 'reporter user id',
  `reporttype` varchar(50) DEFAULT 'song' COMMENT 'report target type',
  `songid` bigint(20) DEFAULT NULL COMMENT 'song id',
  `commentid` bigint(20) DEFAULT NULL COMMENT 'comment id',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_reports_songid` (`songid`),
  KEY `idx_reports_commentid` (`commentid`),
  KEY `idx_reports_status` (`sfsh`)
) ENGINE = InnoDB AUTO_INCREMENT = 1648714534598 DEFAULT CHARSET = utf8mb4 COMMENT = 'content reports' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of reports
-- ----------------------------

-- ----------------------------
-- Table structure for articles
-- ----------------------------
DROP TABLE IF EXISTS `articles`;
CREATE TABLE `articles` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  `title` varchar(200) NOT NULL COMMENT 'article title',
  `introduction` longtext COMMENT 'article summary',
  `picture` varchar(200) NOT NULL COMMENT 'cover image',
  `content` longtext NOT NULL COMMENT 'article content',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 67 DEFAULT CHARSET = utf8mb4 COMMENT = 'music articles' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of articles
-- ----------------------------
INSERT INTO `articles` (`id`, `addtime`, `title`, `introduction`, `picture`, `content`) VALUES
(1, '2024-05-09 18:00:00', 'Original Music Launch', 'Platform launch article', 'upload/1715250254354.png', '<p>Welcome to the original music sharing platform.</p>');

-- ----------------------------
-- Table structure for interactions
-- ----------------------------
DROP TABLE IF EXISTS `interactions`;
CREATE TABLE `interactions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  `userid` bigint(20) NOT NULL COMMENT 'user id',
  `refid` bigint(20) DEFAULT NULL COMMENT 'target id',
  `tablename` varchar(200) DEFAULT NULL COMMENT 'target table',
  `name` varchar(200) NOT NULL COMMENT 'target name',
  `picture` varchar(200) NOT NULL COMMENT 'target picture',
  `type` varchar(200) DEFAULT '1' COMMENT '1 favorite, 21 like',
  `inteltype` varchar(200) DEFAULT NULL COMMENT 'recommendation type',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_interactions_user_target` (`userid`, `refid`, `tablename`, `type`)
) ENGINE = InnoDB AUTO_INCREMENT = 1715250654087 DEFAULT CHARSET = utf8mb4 COMMENT = 'favorites and likes' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of interactions
-- ----------------------------
INSERT INTO `interactions` (`id`, `addtime`, `userid`, `refid`, `tablename`, `name`, `picture`, `type`, `inteltype`) VALUES
(1715250654086, '2024-05-09 18:30:53', 16, 1715250280876, 'songs', 'Prairie Song', 'upload/1715250254354.png', '1', NULL);

-- ----------------------------
-- Table structure for auth_tokens
-- ----------------------------
DROP TABLE IF EXISTS `auth_tokens`;
CREATE TABLE `auth_tokens` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `userid` bigint(20) NOT NULL COMMENT 'user id',
  `username` varchar(100) NOT NULL COMMENT 'username',
  `tablename` varchar(100) DEFAULT NULL COMMENT 'source table',
  `role` varchar(100) DEFAULT NULL COMMENT 'role name',
  `token` varchar(200) NOT NULL COMMENT 'login token',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  `expiratedtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'expire time',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_auth_tokens_token` (`token`)
) ENGINE = InnoDB AUTO_INCREMENT = 4 DEFAULT CHARSET = utf8mb4 COMMENT = 'auth tokens' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of auth_tokens
-- ----------------------------
INSERT INTO `auth_tokens` (`id`, `userid`, `username`, `tablename`, `role`, `token`, `addtime`, `expiratedtime`) VALUES
(2, 1, 'abo', 'admins', 'admin', '9p0b1wki7upgdagms62dm3wwtekxla07', '2022-03-31 16:16:01', '2024-05-09 19:59:42'),
(3, 16, 'user1', 'users', 'user', '94bz8fhhb6qrwpd7b95nd6g51u3uejn7', '2024-05-09 18:19:33', '2024-05-09 20:03:53');

-- ----------------------------
-- Table structure for admins
-- ----------------------------
DROP TABLE IF EXISTS `admins`;
CREATE TABLE `admins` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `username` varchar(100) NOT NULL COMMENT 'admin username',
  `password` varchar(100) NOT NULL COMMENT 'admin password',
  `role` varchar(100) DEFAULT 'admin' COMMENT 'admin role',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_admins_username` (`username`)
) ENGINE = InnoDB AUTO_INCREMENT = 2 DEFAULT CHARSET = utf8mb4 COMMENT = 'admin accounts' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of admins
-- ----------------------------
INSERT INTO `admins` (`id`, `username`, `password`, `role`, `addtime`) VALUES
(1, 'admin', 'admin', 'admin', '2024-03-31 16:10:17');

-- ----------------------------
-- Table structure for categories
-- ----------------------------
DROP TABLE IF EXISTS `categories`;
CREATE TABLE `categories` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  `categories` varchar(200) DEFAULT NULL COMMENT 'category name',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_categories_name` (`categories`)
) ENGINE = InnoDB AUTO_INCREMENT = 1648714634726 DEFAULT CHARSET = utf8mb4 COMMENT = 'song categories' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of categories
-- ----------------------------
INSERT INTO `categories` (`id`, `addtime`, `categories`) VALUES
(21, '2022-03-31 16:10:17', 'Rock'),
(22, '2022-03-31 16:10:17', 'Folk'),
(23, '2022-03-31 16:10:17', 'Pop'),
(24, '2022-03-31 16:10:17', 'Classical');

-- ----------------------------
-- Table structure for songs
-- ----------------------------
DROP TABLE IF EXISTS `songs`;
CREATE TABLE `songs` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  `categories` varchar(200) NOT NULL COMMENT 'category name',
  `yinlemingcheng` varchar(200) NOT NULL COMMENT 'song title',
  `yinleshipin` varchar(200) NOT NULL COMMENT 'song file',
  `quyu` varchar(200) DEFAULT NULL COMMENT 'region',
  `shipinfengmian` varchar(200) DEFAULT NULL COMMENT 'cover image',
  `fabushijian` date NOT NULL COMMENT 'publish date',
  `geci` varchar(200) DEFAULT NULL COMMENT 'lyrics file',
  `jianjie` longtext COMMENT 'summary',
  `chuangzuobeijing` longtext COMMENT 'creative background',
  `yonghuzhanghao` varchar(200) DEFAULT NULL COMMENT 'creator account',
  `yonghuxingming` varchar(200) DEFAULT NULL COMMENT 'creator name',
  `thumbsupnum` int(11) NOT NULL DEFAULT 0 COMMENT 'like count',
  `crazilynum` int(11) NOT NULL DEFAULT 0 COMMENT 'dislike count',
  `clicktime` datetime(0) DEFAULT NULL COMMENT 'last clicked time',
  `clicknum` int(11) NOT NULL DEFAULT 0 COMMENT 'view count',
  `userid` bigint(20) NOT NULL COMMENT 'creator user id',
  `copyright_statement` varchar(500) NOT NULL DEFAULT '' COMMENT 'copyright statement',
  `license_type` varchar(100) NOT NULL DEFAULT 'original' COMMENT 'license type',
  `license_expire_time` date DEFAULT NULL COMMENT 'license expire time',
  `audit_status` varchar(40) NOT NULL DEFAULT 'approved' COMMENT 'audit status',
  `original_claim` varchar(40) NOT NULL DEFAULT 'original' COMMENT 'original claim',
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_songs_userid` (`userid`),
  KEY `idx_songs_category` (`categories`),
  KEY `idx_songs_audit_status` (`audit_status`),
  CONSTRAINT `chk_songs_thumbsupnum_non_negative` CHECK (`thumbsupnum` >= 0),
  CONSTRAINT `chk_songs_crazilynum_non_negative` CHECK (`crazilynum` >= 0),
  CONSTRAINT `chk_songs_clicknum_non_negative` CHECK (`clicknum` >= 0)
) ENGINE = InnoDB AUTO_INCREMENT = 1715250747928 DEFAULT CHARSET = utf8mb4 COMMENT = 'songs' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of songs
-- ----------------------------
INSERT INTO `songs` (`id`, `addtime`, `categories`, `yinlemingcheng`, `yinleshipin`, `quyu`, `shipinfengmian`, `fabushijian`, `geci`, `jianjie`, `chuangzuobeijing`, `yonghuzhanghao`, `yonghuxingming`, `thumbsupnum`, `crazilynum`, `clicktime`, `clicknum`, `userid`, `copyright_statement`, `license_type`, `license_expire_time`, `audit_status`, `original_claim`) VALUES
(1715250280876, '2024-05-09 18:24:40', 'Rock', 'Prairie Song', 'upload/1715250234140.mp4', 'Mainland', 'upload/1715250254354.png', '2024-05-09', 'upload/1715250345339.txt', 'Original rock song', '<p>Background for the original song.</p>', 'user1', 'User One', 0, 0, '2024-05-09 19:03:53', 9, 16, 'Uploader claims this work is original.', 'original', NULL, 'approved', 'original'),
(1715250747927, '2024-05-09 18:32:27', 'Pop', 'Demo Song', 'upload/1715250710949.mp4', 'Mainland', 'upload/1715250720265.png', '2024-05-09', 'upload/1715250728599.txt', 'Original demo song', '<p>Demo song background.</p>', 'user1', 'User One', 0, 0, NULL, 0, 16, 'Uploader claims this work is original.', 'original', NULL, 'approved', 'original');

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT COMMENT 'primary key',
  `addtime` timestamp(0) NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'created time',
  `yonghuzhanghao` varchar(200) NOT NULL COMMENT 'user account',
  `mima` varchar(200) NOT NULL COMMENT 'password',
  `yonghuxingming` varchar(200) NOT NULL COMMENT 'display name',
  `touxiang` varchar(200) DEFAULT NULL COMMENT 'avatar',
  `xingbie` varchar(200) DEFAULT NULL COMMENT 'gender',
  `nianling` varchar(200) DEFAULT NULL COMMENT 'age',
  `lianxidianhua` varchar(200) DEFAULT NULL COMMENT 'phone',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_users_account` (`yonghuzhanghao`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 1648714428128 DEFAULT CHARSET = utf8mb4 COMMENT = 'front users' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` (`id`, `addtime`, `yonghuzhanghao`, `mima`, `yonghuxingming`, `touxiang`, `xingbie`, `nianling`, `lianxidianhua`) VALUES
(16, '2022-03-31 16:10:17', 'user1', '123456', 'User One', 'upload/yonghu_touxiang6.jpg', 'male', '26', '13823888886');

-- ----------------------------
-- Table structure for comment_likes
-- ----------------------------
DROP TABLE IF EXISTS `comment_likes`;
CREATE TABLE `comment_likes` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `comment_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `addtime` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_comment_likes` (`comment_id`, `user_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'comment likes' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Table structure for comment_replies
-- ----------------------------
DROP TABLE IF EXISTS `comment_replies`;
CREATE TABLE `comment_replies` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `comment_id` bigint(20) NOT NULL,
  `song_id` bigint(20) NOT NULL,
  `user_id` bigint(20) NOT NULL,
  `nickname` varchar(200) DEFAULT NULL,
  `content` longtext NOT NULL,
  `addtime` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_comment_replies_comment` (`comment_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'comment replies' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Table structure for comment_reports
-- ----------------------------
DROP TABLE IF EXISTS `comment_reports`;
CREATE TABLE `comment_reports` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `comment_id` bigint(20) NOT NULL,
  `song_id` bigint(20) NOT NULL,
  `comment_user_id` bigint(20) NOT NULL,
  `reporter_id` bigint(20) NOT NULL,
  `nickname` varchar(200) DEFAULT NULL,
  `reason` varchar(255) NOT NULL,
  `content` longtext DEFAULT NULL,
  `addtime` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_comment_reports_comment` (`comment_id`),
  KEY `idx_comment_reports_song` (`song_id`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'comment reports' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Table structure for notice_reads
-- ----------------------------
DROP TABLE IF EXISTS `notice_reads`;
CREATE TABLE `notice_reads` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` bigint(20) NOT NULL,
  `notification_key` varchar(255) NOT NULL,
  `addtime` timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `uk_notice_reads` (`user_id`, `notification_key`)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4 COMMENT = 'notification read state' ROW_FORMAT = Dynamic;

SET FOREIGN_KEY_CHECKS = 1;
