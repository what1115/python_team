<template>
  <div class="detail-page">
    <Header />
    <div class="detail-content" v-if="detailData.id">
      <div class="hero">
        <div class="cover-wrap">
          <img :src="detailCover" :alt="detailData.title" class="cover" />
        </div>
        <div class="info">
          <div class="badge-row">
            <span class="badge">{{ detailData.status === '0' ? '招募中' : '已结束' }}</span>
            <span class="meta">分类：{{ detailData.classification_title || '未分类' }}</span>
          </div>
          <h1 class="title">{{ detailData.title }}</h1>
          <p class="summary">{{ detailData.zongzhi || '暂无简介' }}</p>
          <div class="meta-list">
            <div class="meta-item">地点：{{ detailData.location || '暂无' }}</div>
            <div class="meta-item">邮箱：{{ detailData.email || '暂无' }}</div>
            <div class="meta-item">电话：{{ detailData.mobile || '暂无' }}</div>
            <div class="meta-item">发布时间：{{ formatDate(detailData.create_time) }}</div>
          </div>
          <div class="stats">
            <div class="stat-card">
              <div class="stat-label">浏览</div>
              <div class="stat-value">{{ detailData.pv || 0 }}</div>
            </div>
            <div class="stat-card">
              <div class="stat-label">想看</div>
              <div class="stat-value">{{ detailData.wish_count || 0 }}</div>
            </div>
            <div class="stat-card">
              <div class="stat-label">收藏</div>
              <div class="stat-value">{{ detailData.collect_count || 0 }}</div>
            </div>
          </div>
          <div class="actions">
            <button class="primary-btn" @click="handleOrder">立即申请</button>
            <button class="ghost-btn" @click="addToWish">想加入</button>
            <button class="ghost-btn" @click="collect">收藏</button>
            <button class="ghost-btn" @click="share">分享</button>
          </div>
        </div>
      </div>

      <div class="content-grid">
        <div class="main-column">
          <div class="panel">
            <div class="panel-tabs">
              <span
                v-for="(item, index) in tabData"
                :key="item"
                :class="['tab', { active: selectTabIndex === index }]"
                @click="selectTab(index)"
              >
                {{ item }}
              </span>
            </div>
            <div v-if="selectTabIndex === 0" class="panel-body prose">
              {{ detailData.description || '暂无详细介绍' }}
            </div>
            <div v-else class="panel-body">
              <div class="comment-editor">
                <img :src="AvatarIcon" class="avatar" alt="avatar" />
                <input ref="commentRef" class="comment-input" placeholder="说点什么吧..." />
                <button class="send-btn" @click="sendComment">发布</button>
              </div>
              <div class="comment-toolbar">
                <span>共 {{ commentData.length }} 条评论</span>
                <div class="sort-group">
                  <span :class="{ active: sortIndex === 0 }" @click="sortCommentList('recent')">最新</span>
                  <span :class="{ active: sortIndex === 1 }" @click="sortCommentList('hot')">最热</span>
                </div>
              </div>
              <div v-if="commentData.length" class="comment-list">
                <div v-for="item in commentData" :key="item.id" class="comment-item">
                  <div class="comment-head">
                    <img :src="AvatarIcon" class="avatar sm" alt="avatar" />
                    <div class="comment-user">
                      <div class="name">{{ item.username || '匿名用户' }}</div>
                      <div class="time">{{ item.comment_time }}</div>
                    </div>
                    <button class="like-btn" @click="like(item.id)">点赞 {{ item.like_count || 0 }}</button>
                  </div>
                  <div class="comment-content">{{ item.content }}</div>
                </div>
              </div>
              <div v-else class="empty">还没有评论，来抢个沙发吧。</div>
            </div>
          </div>
        </div>

        <div class="side-column">
          <div class="panel">
            <div class="side-title">相关推荐</div>
            <div v-if="recommendData.length" class="recommend-list">
              <div v-for="item in recommendData" :key="item.id" class="recommend-item" @click="handleDetail(item)">
                <img :src="item.cover || fallbackCover" class="recommend-cover" :alt="item.title" />
                <div class="recommend-info">
                  <div class="recommend-name">{{ item.title }}</div>
                  <div class="recommend-meta">{{ item.classification_title || '未分类' }}</div>
                </div>
              </div>
            </div>
            <div v-else class="empty">暂无推荐内容</div>
          </div>
        </div>
      </div>
    </div>
    <div v-else class="loading-state">正在加载详情...</div>
    <Footer />
  </div>
</template>

<script setup>
  import { computed, onMounted, ref } from 'vue';
  import { message } from 'ant-design-vue';
  import { useRoute, useRouter } from 'vue-router/dist/vue-router';
  import Header from '/@/views/index/components/header.vue';
  import Footer from '/@/views/index/components/footer.vue';
  import AvatarIcon from '/@/assets/images/avatar.jpg';
  import { BASE_URL } from '/@/store/constants';
  import { useUserStore } from '/@/store';
  import { detailApi, listApi as listThingList, addWishUserApi, addCollectUserApi } from '/@/api/index/thing';
  import { listThingCommentsApi, createApi as createCommentApi, likeApi } from '/@/api/index/comment';
  import { createApi as createOrderApi } from '/@/api/index/order';

  const router = useRouter();
  const route = useRoute();
  const userStore = useUserStore();

  const fallbackCover = '';
  const thingId = ref('');
  const detailData = ref({});
  const tabData = ref(['社团简介', '评论']);
  const selectTabIndex = ref(0);
  const commentData = ref([]);
  const recommendData = ref([]);
  const sortIndex = ref(0);
  const order = ref('recent');
  const commentRef = ref();

  const detailCover = computed(() => {
    if (!detailData.value.cover) {
      return fallbackCover;
    }
    return detailData.value.cover.startsWith('http') ? detailData.value.cover : BASE_URL + detailData.value.cover;
  });

  onMounted(() => {
    thingId.value = String(route.query.id || '').trim();
    if (!thingId.value) {
      message.error('缺少详情参数');
      return;
    }
    getThingDetail();
    getRecommendThing();
    getCommentList();
  });

  const formatDate = (value) => {
    if (!value) return '暂无';
    return String(value).replace('T', ' ').slice(0, 19);
  };

  const selectTab = (index) => {
    selectTabIndex.value = index;
  };

  const getThingDetail = () => {
    detailApi({ id: thingId.value })
      .then((res) => {
        detailData.value = res.data || {};
      })
      .catch(() => {
        message.error('获取详情失败');
      });
  };

  const getRecommendThing = () => {
    listThingList({ sort: 'recommend' })
      .then((res) => {
        recommendData.value = (res.data || [])
          .filter((item) => item.id !== Number(thingId.value))
          .slice(0, 6)
          .map((item) => ({
            ...item,
            cover: item.cover ? BASE_URL + item.cover : fallbackCover,
          }));
      })
      .catch(() => {
        recommendData.value = [];
      });
  };

  const getCommentList = () => {
    listThingCommentsApi({ thingId: thingId.value, order: order.value })
      .then((res) => {
        commentData.value = res.data || [];
      })
      .catch(() => {
        commentData.value = [];
      });
  };

  const addToWish = () => {
    const username = userStore.user_name;
    if (!username) {
      message.warn('请先登录');
      return;
    }
    addWishUserApi({ thingId: thingId.value, username })
      .then((res) => {
        message.success(res.msg || '操作成功');
        getThingDetail();
      })
      .catch((err) => {
        message.error(err?.msg || '操作失败');
      });
  };

  const collect = () => {
    const username = userStore.user_name;
    if (!username) {
      message.warn('请先登录');
      return;
    }
    addCollectUserApi({ thingId: thingId.value, username })
      .then((res) => {
        message.success(res.msg || '收藏成功');
        getThingDetail();
      })
      .catch((err) => {
        message.error(err?.msg || '收藏失败');
      });
  };

  const share = () => {
    const content = `分享一个社团：${window.location.href}`;
    const shareHref = `http://service.weibo.com/share/share.php?title=${encodeURIComponent(content)}`;
    window.open(shareHref, '_blank');
  };

  const handleOrder = () => {
    const userId = userStore.user_id;
    if (!userId) {
      message.warn('请先登录');
      return;
    }

    const formData = new FormData();
    formData.append('user', userId);
    formData.append('thing', thingId.value);
    formData.append('count', '1');
    createOrderApi(formData)
      .then(() => {
        message.success('申请成功');
      })
      .catch((err) => {
        message.error(err?.msg || '申请失败');
      });
  };

  const sendComment = () => {
    const text = commentRef.value?.value?.trim?.() || '';
    if (!text) {
      return;
    }
    const userId = userStore.user_id;
    if (!userId) {
      message.warn('请先登录');
      router.push({ name: 'login' });
      return;
    }
    createCommentApi({ content: text, thing: thingId.value, user: userId })
      .then(() => {
        commentRef.value.value = '';
        getCommentList();
      })
      .catch((err) => {
        message.error(err?.msg || '评论失败');
      });
  };

  const like = (commentId) => {
    likeApi({ commentId })
      .then(() => {
        getCommentList();
      })
      .catch((err) => {
        message.error(err?.msg || '点赞失败');
      });
  };

  const sortCommentList = (sortType) => {
    sortIndex.value = sortType === 'recent' ? 0 : 1;
    order.value = sortType;
    getCommentList();
  };

  const handleDetail = (item) => {
    router.push({ name: 'detail', query: { id: item.id } });
    thingId.value = String(item.id);
    getThingDetail();
    getRecommendThing();
    getCommentList();
  };
</script>

<style scoped lang="less">
  .detail-page {
    min-height: 100vh;
    background:
      radial-gradient(circle at top left, rgba(113, 166, 255, 0.16), transparent 26%),
      linear-gradient(180deg, #f8fbff 0%, #ffffff 30%, #f6f8fc 100%);
  }

  .detail-content {
    width: 1180px;
    margin: 28px auto 56px;
  }

  .hero {
    display: grid;
    grid-template-columns: 320px 1fr;
    gap: 32px;
    padding: 28px;
    border: 1px solid #e7eef8;
    border-radius: 24px;
    background: rgba(255, 255, 255, 0.92);
    box-shadow: 0 24px 70px rgba(78, 113, 162, 0.12);
  }

  .cover-wrap {
    border-radius: 20px;
    overflow: hidden;
    background: linear-gradient(135deg, #dce9ff, #f0f5ff);
    min-height: 320px;
  }

  .cover {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }

  .info {
    display: flex;
    flex-direction: column;
  }

  .badge-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 14px;
  }

  .badge {
    display: inline-flex;
    align-items: center;
    padding: 6px 12px;
    border-radius: 999px;
    background: #e8f2ff;
    color: #1b63d8;
    font-size: 13px;
    font-weight: 600;
  }

  .meta {
    color: #6480a3;
    font-size: 14px;
  }

  .title {
    margin: 0;
    color: #15304f;
    font-size: 34px;
    line-height: 1.2;
  }

  .summary {
    margin: 14px 0 22px;
    color: #48627f;
    font-size: 16px;
    line-height: 1.8;
  }

  .meta-list {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px 18px;
  }

  .meta-item {
    color: #3e5876;
    font-size: 14px;
    padding: 12px 14px;
    border-radius: 14px;
    background: #f5f8fd;
  }

  .stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin-top: 22px;
  }

  .stat-card {
    padding: 16px 18px;
    border-radius: 18px;
    background: linear-gradient(180deg, #ffffff, #f4f8ff);
    border: 1px solid #e4edf9;
  }

  .stat-label {
    color: #7890aa;
    font-size: 13px;
    margin-bottom: 8px;
  }

  .stat-value {
    color: #102844;
    font-size: 28px;
    font-weight: 700;
  }

  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-top: 24px;
  }

  .primary-btn,
  .ghost-btn,
  .send-btn,
  .like-btn {
    border: 0;
    cursor: pointer;
    transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
  }

  .primary-btn:hover,
  .ghost-btn:hover,
  .send-btn:hover,
  .like-btn:hover {
    transform: translateY(-1px);
  }

  .primary-btn {
    height: 42px;
    padding: 0 20px;
    border-radius: 12px;
    background: linear-gradient(135deg, #2a77ff, #5c97ff);
    color: #fff;
    font-size: 14px;
    font-weight: 600;
    box-shadow: 0 14px 24px rgba(73, 120, 215, 0.24);
  }

  .ghost-btn {
    height: 42px;
    padding: 0 18px;
    border-radius: 12px;
    background: #eef4ff;
    color: #295da8;
    font-size: 14px;
    font-weight: 600;
  }

  .content-grid {
    display: grid;
    grid-template-columns: minmax(0, 1fr) 320px;
    gap: 24px;
    margin-top: 24px;
  }

  .panel {
    border-radius: 24px;
    border: 1px solid #e7eef8;
    background: rgba(255, 255, 255, 0.92);
    box-shadow: 0 18px 56px rgba(78, 113, 162, 0.1);
    overflow: hidden;
  }

  .panel-tabs {
    display: flex;
    gap: 24px;
    padding: 22px 24px 0;
    border-bottom: 1px solid #edf2f9;
  }

  .tab {
    position: relative;
    padding-bottom: 16px;
    color: #7790aa;
    font-size: 15px;
    cursor: pointer;
  }

  .tab.active {
    color: #15304f;
    font-weight: 700;
  }

  .tab.active::after {
    content: '';
    position: absolute;
    left: 0;
    right: 0;
    bottom: -1px;
    height: 3px;
    border-radius: 999px;
    background: #2d75ff;
  }

  .panel-body {
    padding: 24px;
  }

  .prose {
    white-space: pre-wrap;
    color: #405a78;
    font-size: 15px;
    line-height: 1.9;
  }

  .comment-editor {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    object-fit: cover;
    background: #e9eef6;
  }

  .avatar.sm {
    width: 38px;
    height: 38px;
  }

  .comment-input {
    flex: 1;
    height: 42px;
    border: 1px solid #d8e2f0;
    border-radius: 12px;
    padding: 0 14px;
    background: #f8fbff;
    outline: none;
    color: #15304f;
  }

  .send-btn {
    height: 42px;
    padding: 0 18px;
    border-radius: 12px;
    background: #2d75ff;
    color: #fff;
    font-weight: 600;
  }

  .comment-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 22px 0 10px;
    color: #68829f;
    font-size: 14px;
  }

  .sort-group {
    display: flex;
    gap: 18px;
  }

  .sort-group span {
    cursor: pointer;
  }

  .sort-group .active {
    color: #15304f;
    font-weight: 700;
  }

  .comment-item + .comment-item {
    border-top: 1px dashed #d9e4f2;
  }

  .comment-head {
    display: flex;
    align-items: center;
    gap: 12px;
    padding-top: 18px;
  }

  .comment-user {
    flex: 1;
  }

  .name {
    color: #15304f;
    font-weight: 600;
  }

  .time {
    color: #8aa0b8;
    font-size: 12px;
    margin-top: 3px;
  }

  .like-btn {
    height: 34px;
    padding: 0 12px;
    border-radius: 10px;
    background: #edf4ff;
    color: #295da8;
    font-size: 13px;
  }

  .comment-content {
    margin: 10px 0 0 50px;
    padding-bottom: 18px;
    color: #405a78;
    line-height: 1.8;
  }

  .side-title {
    padding: 22px 24px 0;
    color: #15304f;
    font-size: 18px;
    font-weight: 700;
  }

  .recommend-list {
    padding: 16px 18px 18px;
  }

  .recommend-item {
    display: grid;
    grid-template-columns: 84px 1fr;
    gap: 12px;
    padding: 10px;
    border-radius: 16px;
    cursor: pointer;
  }

  .recommend-item:hover {
    background: #f5f8fd;
  }

  .recommend-item + .recommend-item {
    margin-top: 6px;
  }

  .recommend-cover {
    width: 84px;
    height: 64px;
    border-radius: 12px;
    object-fit: cover;
    background: #eef3fa;
  }

  .recommend-name {
    color: #15304f;
    font-size: 14px;
    font-weight: 600;
    line-height: 1.5;
  }

  .recommend-meta {
    margin-top: 8px;
    color: #7f95ac;
    font-size: 12px;
  }

  .empty,
  .loading-state {
    color: #7f95ac;
    font-size: 14px;
  }

  .loading-state {
    width: 1180px;
    margin: 40px auto;
    padding: 40px;
    border-radius: 24px;
    background: rgba(255, 255, 255, 0.85);
    border: 1px solid #e7eef8;
  }

  @media (max-width: 1200px) {
    .detail-content,
    .loading-state {
      width: calc(100% - 32px);
    }

    .content-grid,
    .hero {
      grid-template-columns: 1fr;
    }
  }
</style>
