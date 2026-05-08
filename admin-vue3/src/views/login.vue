<template>
  <div class="login-page">
    <LoginPanel />
  </div>
</template>

<script setup>
import LoginPanel from "@/components/common/LoginPanel.vue";
</script>

<style lang="scss" scoped>
.login-page {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  box-sizing: border-box;
  overflow: hidden;
  background: #f8fafc;
}

.login-page::before {
  content: "";
  position: absolute;
  inset: -18px;
  background:
    radial-gradient(circle at top left, rgba(167, 220, 255, 0.72), transparent 36%),
    radial-gradient(circle at 80% 18%, rgba(79, 180, 255, 0.38), transparent 30%),
    linear-gradient(180deg, #dff4ff 0%, #cbeafe 42%, #eaf8ff 100%);
  filter: blur(10px);
  transform: scale(1.04);
}

.login-page::after {
  content: "";
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.28);
}

@media (max-width: 520px) {
  .login-page {
    padding: 16px;
  }
}
</style>
