<template>
  <section v-if="article" class="article-detail">
    <div class="hero">
      <img v-if="article.picture" :src="asset(article.picture)" alt="article" />
      <div class="hero-copy">
        <p class="eyebrow">Music Article</p>
        <h1>{{ article.title }}</h1>
        <p class="meta">{{ formatDate(article.addtime) }}</p>
        <p class="intro">{{ article.introduction || "No summary yet" }}</p>
        <div class="hero-actions">
          <button type="button" @click="goBack">Back</button>
          <button class="primary" type="button" @click="goDiscover">Discover</button>
        </div>
      </div>
    </div>

    <article class="body">
      <div v-if="article.content" class="rich" v-html="article.content"></div>
      <p v-else>No article content yet</p>
    </article>
  </section>
</template>

<script setup>
import { onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import base from "@/utils/base";
import http from "@/utils/http";

const route = useRoute();
const router = useRouter();
const baseUrl = base.get().url;
const article = ref(null);

function asset(value) {
  return `${baseUrl}${value || ""}`;
}

function formatDate(value) {
  return value ? String(value).slice(0, 19) : "";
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
  if (!id) return;
  const { data } = await http({ url: `/articles/detail/${id}`, method: "get" });
  article.value = data?.data || null;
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
  padding: 22px 0 26px;
}

.hero {
  display: grid;
  grid-template-columns: 360px 1fr;
  gap: 22px;
  padding: 22px;
  border-radius: 18px;
  background: linear-gradient(120deg, #dff4ff, #bde4fb);
  border: 1px solid #c7e6f7;
}

.hero img {
  width: 100%;
  height: 260px;
  object-fit: cover;
  border-radius: 14px;
}

.hero-copy {
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.eyebrow {
  color: #2f86d1;
  font-weight: 700;
  letter-spacing: 1px;
}

.hero-copy h1 {
  margin-top: 10px;
  color: #18354a;
  font-size: 44px;
  line-height: 1.12;
}

.meta {
  margin-top: 12px;
  color: #55778f;
}

.intro {
  margin-top: 12px;
  color: #35556a;
  line-height: 1.8;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 16px;
}

.hero-actions button {
  height: 38px;
  padding: 0 16px;
  border: 0;
  border-radius: 999px;
  color: #2c4b61;
  background: rgba(255, 255, 255, 0.82);
  cursor: pointer;
}

.hero-actions button.primary {
  color: #fff;
  background: linear-gradient(135deg, #2563eb, #0ea5e9);
}

.body {
  margin-top: 18px;
  padding: 24px;
  border-radius: 18px;
  background: #f8fcff;
  border: 1px solid #dbeef9;
  color: #284256;
  line-height: 1.9;
}

.rich :deep(p) {
  margin: 0 0 14px;
}

@media (max-width: 900px) {
  .hero {
    grid-template-columns: 1fr;
  }

  .hero img {
    height: 220px;
  }

  .hero-copy h1 {
    font-size: 32px;
  }
}
</style>
