# springbooton398-backend-v4

这是基于旧项目 `springbooton398` 新建的一套迁移后端。
目标不是一次性推翻旧后端，而是先保留旧系统可运行，再逐步把管理端迁到新的 Spring Boot 4 后端上。

## 当前技术栈

- Spring Boot `4.0.5`
- Java `21` 目标版本
- Maven
- MySQL 8

## 当前已完成

- 新后端骨架已建立
- 统一返回结构 `R`
- Token 鉴权兼容旧前端
- 通用 CRUD、登录、注册、会话、上传下载接口
- `admin-vue3` 已切到默认请求 `8088` 新后端
- 音乐分享模块补齐了点击量、点赞、智能排序兼容
- 兼容接口已覆盖：
  - `/page`
  - `/list`
  - `/lists`
  - `/query`
  - `/info/{id}`
  - `/detail/{id}`
  - `/save`
  - `/add`
  - `/update`
  - `/delete`
  - `/remind/{columnName}/{type}`

## 目录说明

- `src/main/java/com/jlwl/springbooton398v4/common`
  - 通用返回、鉴权、异常、数据库兼容层
- `src/main/java/com/jlwl/springbooton398v4/config`
  - Web、CORS、Tomcat 协议兼容配置
- `src/main/java/com/jlwl/springbooton398v4/modules`
  - 各业务模块控制器
- `src/main/resources/application.yml`
  - 端口、数据库、上下文路径、上传目录等配置
- `run-dev.cmd`
  - 本机开发启动脚本

## 与 admin-vue3 的关系

`admin-vue3` 不需要重写。
当前已经改成默认代理到：

- `http://localhost:8088/springbooton398`

对应文件：

- [vite.config.js](E:/javaCode/springbooton398/admin-vue3/vite.config.js)
- [base.js](E:/javaCode/springbooton398/admin-vue3/src/utils/base.js)

## 启动方式

推荐直接运行：

```bat
run-dev.cmd
```

或者：

```bat
mvn spring-boot:run
```

默认访问地址：

- 后端：`http://localhost:8088/springbooton398`
- 健康检查：`http://localhost:8088/springbooton398/api/system/health`

## 本机兼容说明

你这台机器当前跑的是 `JDK 25`。
Spring Boot 4 默认嵌入的 Tomcat 11 在这里会触发 Windows loopback 问题，所以项目里额外加了：

- [TomcatProtocolConfig.java](E:/javaCode/springbooton398/springbooton398-backend-v4/src/main/java/com/jlwl/springbooton398v4/config/TomcatProtocolConfig.java)

它会把协议切到 `Http11Nio2Protocol`，这样新后端就能正常启动。

## 下一步建议

1. 先用 `run-dev.cmd` 起新后端，再启动 `admin-vue3` 做页面联调。
2. 如果某个业务页还报缺接口，再按模块继续补剩余的特殊接口。
3. 等新后端稳定后，再决定是否下线旧的 `8080` 老后端。
