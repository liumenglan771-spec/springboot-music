<template>
  <div class="home-comment">
    <div class="title">用户留言</div>
    <div class="comment-list">
      <div v-for="(item, index) in list" :key="index" class="comment-item">
        <div class="user-content">
          <el-image class="avatar" :src="item.avatar" />
          <span class="user">{{ item.name }}</span>
        </div>
        <div class="comment">{{ item.content }}</div>
        <div class="create-time">{{ item.createTime }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
const list = [
  {
    name: 'MaskLin',
    avatar: 'https://fuss10.elemecdn.com/e/5d/4a731a90594a4af544c0c25941171jpeg.jpeg',
    content: '只要坚持热爱和创作，作品总会遇到真正喜欢它的人。',
    createTime: '5月2日 00:00'
  },
  {
    name: 'MaskLin',
    avatar: 'https://fuss10.elemecdn.com/e/5d/4a731a90594a4af544c0c25941171jpeg.jpeg',
    content: '作者太厉害了。',
    createTime: '5月4日 00:00'
  },
  {
    name: 'MaskLin',
    avatar: 'https://fuss10.elemecdn.com/e/5d/4a731a90594a4af544c0c25941171jpeg.jpeg',
    content: '旋律很抓耳，已经单曲循环了。',
    createTime: '5月4日 00:00'
  },
  {
    name: 'MaskLin',
    avatar: 'https://fuss10.elemecdn.com/e/5d/4a731a90594a4af544c0c25941171jpeg.jpeg',
    content: '期待作者的新作品。',
    createTime: '5月4日 00:00'
  }
]
</script>

<style lang="scss" scoped>
.home-comment {
  background: #ffffff;

  .title {
    padding: 10px;
    color: #666;
    font-size: 18px;
    font-weight: 700;
    border-bottom: 1px solid #eeeeee;
  }

  .comment-list {
    padding: 10px;

    .comment-item {
      padding: 10px;
      border-bottom: 1px solid #eeeeee;

      .user-content {
        display: flex;
        align-items: center;

        .user {
          margin-left: 10px;
          color: #666;
          font-size: 18px;
          font-weight: 700;
          line-height: 50px;
        }

        .avatar {
          width: 50px;
          height: 50px;
          border-radius: 50%;
        }
      }

      .comment,
      .create-time {
        margin-top: 10px;
        color: #888888;
        font-size: 14px;
      }

      .create-time {
        margin-top: 15px;
      }
    }
  }
}
</style>
