const COMMON_BUTTONS = ["新增", "查看", "修改", "删除"];

const menu = {
  list() {
    return [
      {
        backMenu: [
          {
            menu: "用户管理",
            child: [
              {
                appFrontIcon: "cuIcon-explore",
                buttons: COMMON_BUTTONS,
                menu: "用户管理",
                menuJump: "List",
                tableName: "users",
              },
            ],
          },
          {
            menu: "内容管理",
            child: [
              {
                appFrontIcon: "cuIcon-brand",
                buttons: COMMON_BUTTONS,
                menu: "音乐分类",
                menuJump: "List",
                tableName: "categories",
              },
              {
                appFrontIcon: "cuIcon-qrcode",
                buttons: ["查看", "修改", "删除", "查看评论", "举报"],
                menu: "音乐分享",
                menuJump: "List",
                tableName: "songs",
              },
              {
                appFrontIcon: "cuIcon-news",
                buttons: COMMON_BUTTONS,
                menu: "文章资讯",
                menuJump: "List",
                tableName: "articles",
              },
              {
                appFrontIcon: "cuIcon-copy",
                buttons: COMMON_BUTTONS,
                menu: "轮播图管理",
                menuJump: "List",
                tableName: "banners",
              },
            ],
          },
          {
            menu: "审核管理",
            child: [
              {
                appFrontIcon: "cuIcon-news",
                buttons: ["查看", "修改", "删除", "审核"],
                menu: "举报管理",
                menuJump: "List",
                tableName: "reports",
              },
              {
                appFrontIcon: "cuIcon-profile",
                buttons: COMMON_BUTTONS,
                menu: "管理员管理",
                menuJump: "List",
                tableName: "admins",
              },
              {
                appFrontIcon: "cuIcon-favor",
                buttons: COMMON_BUTTONS,
                menu: "收藏点赞管理",
                menuJump: "List",
                tableName: "interactions",
              },
              {
                appFrontIcon: "cuIcon-message",
                buttons: COMMON_BUTTONS,
                menu: "评论管理",
                menuJump: "List",
                tableName: "comments",
              },
            ],
          },
        ],
        frontMenu: [
          {
            menu: "音乐分享",
            child: [
              {
                appFrontIcon: "cuIcon-flashlightopen",
                buttons: ["查看", "查看评论", "举报"],
                menu: "音乐列表",
                menuJump: "List",
                tableName: "songs",
              },
            ],
          },
        ],
        hasBackLogin: "yes",
        hasBackRegister: "no",
        hasFrontLogin: "no",
        hasFrontRegister: "no",
        roleName: "管理员",
        tableName: "admins",
      },
      {
        backMenu: [
          {
            menu: "创作者内容",
            child: [
              {
                appFrontIcon: "cuIcon-qrcode",
                buttons: ["新增", "查看", "修改", "删除", "查看评论"],
                menu: "我的音乐",
                menuJump: "List",
                tableName: "songs",
              },
              {
                appFrontIcon: "cuIcon-news",
                buttons: COMMON_BUTTONS,
                menu: "举报记录",
                menuJump: "List",
                tableName: "reports",
              },
              {
                appFrontIcon: "cuIcon-favor",
                buttons: COMMON_BUTTONS,
                menu: "收藏点赞",
                menuJump: "List",
                tableName: "interactions",
              },
            ],
          },
        ],
        frontMenu: [
          {
            menu: "音乐分享",
            child: [
              {
                appFrontIcon: "cuIcon-flashlightopen",
                buttons: ["查看", "查看评论", "举报"],
                menu: "音乐列表",
                menuJump: "List",
                tableName: "songs",
              },
            ],
          },
        ],
        hasBackLogin: "yes",
        hasBackRegister: "no",
        hasFrontLogin: "yes",
        hasFrontRegister: "yes",
        roleName: "用户",
        tableName: "users",
      },
    ];
  },
};

export default menu;
