<template>
  <section class="article-detail">
    <div v-if="loading" class="state-panel">正在加载资讯...</div>

    <div v-else-if="!article" class="state-panel">
      <h2>未找到资讯</h2>
      <p>该资讯可能已被删除或暂未发布。</p>
      <button type="button" @click="goDiscover">返回发现页</button>
    </div>

    <template v-else>
      <header class="detail-hero">
        <div class="cover-wrap">
          <img v-if="coverImage" :src="coverImage" alt="音乐资讯封面" />
          <div v-else class="cover-empty">音乐资讯</div>
        </div>
        <div class="hero-copy">
          <div class="meta-row">
            <span>音乐资讯</span>
            <time>{{ formatDate(article.addtime) }}</time>
          </div>
          <h1>{{ article.title }}</h1>
          <p>{{ article.introduction || "暂无简介" }}</p>
          <div class="hero-actions">
            <button type="button" @click="goBack">返回上一页</button>
            <button class="primary" type="button" @click="goDiscover">浏览更多音乐</button>
          </div>
        </div>
      </header>

      <article class="body">
        <div v-if="article.content" class="rich" v-html="article.content"></div>
        <p v-else class="empty-content">暂无正文内容</p>
      </article>
    </template>
  </section>
</template>

<script setup>
import { computed, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import base from "@/utils/base";
import http from "@/utils/http";

const route = useRoute();
const router = useRouter();
const baseUrl = base.get().url;
const article = ref(null);
const loading = ref(false);

const coverImage = computed(() => asset(article.value?.picture));

function asset(value) {
  const [first] = String(value || "").split(",").filter(Boolean);
  if (!first) return "";
  return first.startsWith("http") ? first : `${baseUrl}${first}`;
}

function formatDate(value) {
  return value ? String(value).slice(0, 10) : "最新发布";
}

function goBack() {
  if (window.history.length > 1) {
    router.back();
    return;
  }
  router.push("/discover");
}

function goDiscover() {
  router.push("/discover");
}

async function loadArticle() {
  const id = Number(route.params.id || 0);
  if (!id) {
    article.value = null;
    return;
  }

  loading.value = true;
  try {
    const { data } = await http({ url: `/articles/detail/${id}`, method: "get" });
    article.value = data?.code === 0 ? data.data || null : null;
  } finally {
    loading.value = false;
  }
}

watch(
  () => route.params.id,
  () => {
    loadArticle();
  }
);

onMounted(() => {
  loadArticle();
});
</script>

<style scoped>
.article-detail {
  padding: 16px 0 24px;
}

.state-panel {
  padding: 26px 20px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  background: #ffffff;
  color: #475569;
  text-align: center;
}

.state-panel h2 {
  margin: 0 0 10px;
  color: #172033;
}

.state-panel button,
.hero-actions button {
  height: 32px;
  padding: 0 12px;
  border: 1px solid #dbe4ef;
  border-radius: 999px;
  color: #1f3b57;
  background: #ffffff;
  cursor: pointer;
}

.detail-hero {
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr);
  overflow: hidden;
  border: 1px solid #dbe7f3;
  border-radius: 8px;
  background: #ffffff;
}

.cover-wrap {
  min-height: 168px;
  background: #eaf3fb;
}

.cover-wrap img,
.cover-empty {
  width: 100%;
  height: 100%;
}

.cover-wrap img {
  object-fit: cover;
}

.cover-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  color: #94a3b8;
  font-size: 16px;
  font-weight: 700;
}

.hero-copy {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 0;
  padding: 18px 22px;
}

.meta-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  color: #64748b;
  font-size: 12px;
}

.meta-row span {
  color: #2563eb;
  font-weight: 700;
}

.hero-copy h1 {
  margin: 8px 0 0;
  color: #132238;
  font-size: 24px;
  line-height: 1.3;
}

.hero-copy p {
  display: -webkit-box;
  margin: 8px 0 0;
  overflow: hidden;
  color: #52657a;
  font-size: 14px;
  line-height: 1.65;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 12px;
}

.hero-actions button.primary {
  border-color: #2563eb;
  color: #fff;
  background: #2563eb;
}

.body {
  margin-top: 12px;
  padding: 20px 22px;
  border: 1px solid #e2e8f0;
  border-radius: 8px;
  background: #ffffff;
  color: #29394d;
  font-size: 15px;
  line-height: 1.85;
}

.rich :deep(p) {
  margin: 0 0 12px;
}

.rich :deep(img) {
  max-width: 100%;
  border-radius: 8px;
}

.empty-content {
  margin: 0;
  color: #94a3b8;
}

@media (max-width: 900px) {
  .detail-hero {
    grid-template-columns: 1fr;
  }

  .cover-wrap {
    min-height: 180px;
  }

  .hero-copy {
    padding: 16px;
  }

  .hero-copy h1 {
    font-size: 22px;
  }

  .body {
    padding: 18px;
  }
}
</style>
