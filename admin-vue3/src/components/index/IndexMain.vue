<template>
  <main class="admin-main" :class="{ home: isHome }">
    <bread-crumbs class="bread-crumbs" />
    <section v-if="!isHome" class="module-intro">
      <div>
        <h2>{{ moduleTitle }}</h2>
        <p>{{ moduleDesc }}</p>
      </div>
    </section>
    <div class="content-shell" :class="{ plain: isHome }">
      <router-view v-slot="{ Component, route: currentRoute }">
        <keep-alive include="AdminHome">
          <component
            :is="Component"
            :key="currentRoute.name === 'home' ? 'home' : currentRoute.fullPath"
          />
        </keep-alive>
      </router-view>
    </div>
  </main>
</template>

<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";

const route = useRoute();

const moduleCopy = {
  home: { title: "工作台", desc: "查看平台数据、最新动态和待审核事项。" },
  center: { title: "个人中心", desc: "维护当前登录账号资料。" },
  updatePassword: { title: "修改密码", desc: "更新当前账号的登录密码。" },
  admins: { title: "管理员管理", desc: "维护后台管理员账号。" },
  users: { title: "用户管理", desc: "查看注册用户和个人资料。" },
  categories: { title: "音乐分类", desc: "维护前台筛选和展示使用的音乐分类。" },
  songs: { title: "音乐分享", desc: "管理音乐作品、封面、音频、歌词和基础信息。" },
  comments: { title: "评论管理", desc: "查看评论动态并处理异常内容。" },
  reports: { title: "举报管理", desc: "审核用户举报并记录处理结果。" },
  articles: { title: "文章资讯", desc: "维护前台展示的文章资讯内容。" },
  banners: { title: "轮播图管理", desc: "管理首页轮播展示图片。" },
};

const isHome = computed(() => route.name === "home");
const currentCopy = computed(() => moduleCopy[String(route.name || "")] || {
  title: "模块管理",
  desc: "继续管理当前模块。",
});
const moduleTitle = computed(() => currentCopy.value.title);
const moduleDesc = computed(() => currentCopy.value.desc);
</script>

<style lang="scss" scoped>
.admin-main {
  min-width: 0;
  padding: 18px 22px 28px;
  box-sizing: border-box;
}

.bread-crumbs {
  margin-bottom: 14px;
}

.module-intro {
  margin-bottom: 14px;
  padding: 20px 22px;
  border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.72);
  box-shadow: 0 18px 34px rgba(51, 65, 85, 0.08);
}

.module-intro h2 {
  margin: 0;
  color: #172a3c;
  font-size: 26px;
}

.module-intro p {
  margin: 8px 0 0;
  color: #627387;
  font-size: 14px;
}

.content-shell {
  min-height: calc(100vh - 194px);
  padding: 16px;
  border: 1px solid rgba(148, 163, 184, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.68);
  box-shadow: 0 14px 34px rgba(51, 65, 85, 0.06);
  box-sizing: border-box;
}

.content-shell.plain {
  min-height: auto;
  padding: 0;
  border: 0;
  border-radius: 0;
  background: transparent;
  box-shadow: none;
}

@media (max-width: 1100px) {
  .admin-main {
    padding: 16px;
  }

  .content-shell {
    min-height: auto;
  }
}
</style>
