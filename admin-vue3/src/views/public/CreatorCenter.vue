<template>
  <section class="creator">
    <aside class="side">
      <div class="brand">{{ T.brand }}</div>
      <nav>
        <a href="javascript:void(0)" class="active">{{ T.creatorCenter }}</a>
      </nav>
      <div class="mine">
        <h4>{{ T.myTitle }}</h4>
        <a href="javascript:void(0)" class="tag" :class="{ active: activeTab === 'favorites' }" @click="activeTab = 'favorites'">
          {{ T.myLiked }}
        </a>
        <a href="javascript:void(0)" class="tag" :class="{ active: activeTab === 'works' }" @click="activeTab = 'works'">
          {{ T.myWorks }}
        </a>
        <a href="javascript:void(0)" class="tag" :class="{ active: activeTab === 'reports' }" @click="activeTab = 'reports'">
          {{ T.myReports }}
        </a>
        <a href="javascript:void(0)" class="tag" :class="{ active: activeTab === 'profile' }" @click="activeTab = 'profile'">
          {{ T.myProfile }}
        </a>
      </div>
    </aside>

    <div class="panel">
      <header class="panel-head">
        <form v-if="activeTab !== 'profile'" class="search-form" @submit.prevent="submitSearch">
          <input
            v-model.trim="searchDraft"
            class="search"
            :placeholder="T.searchPlaceholder"
          />
          <button class="search-btn primary" type="submit">{{ T.search }}</button>
          <button v-if="submittedKeyword" class="search-btn" type="button" @click="clearSearch">{{ T.clearSearch }}</button>
        </form>
        <div class="panel-actions">
          <button v-if="activeTab === 'works'" class="action-btn primary" @click="openPublishDialog()">{{ T.publishSong }}</button>
          <button v-if="activeTab === 'profile'" class="action-btn primary" @click="saveProfile">{{ T.saveProfile }}</button>
          <button class="action-btn" @click="openNotificationDialog">
            {{ T.messageCenter }}
            <span v-if="notificationCount" class="notify-badge">{{ notificationCount }}</span>
          </button>
        </div>
      </header>

      <section class="playlist">
        <img :src="coverUrl(listCover)" alt="cover" />
        <div class="info">
          <h1>{{ currentTitle }}</h1>
          <p>{{ userName }} / {{ createdText }}</p>
          <div class="ops" v-if="activeTab === 'favorites' || activeTab === 'works'">
            <button class="main" @click="playAll">{{ T.playAll }}</button>
            <button @click="openNotificationDialog">
              {{ T.messageCenter }}
              <span v-if="notificationCount" class="notify-badge">{{ notificationCount }}</span>
            </button>
          </div>
        </div>
      </section>

      <section class="quick-filter" v-if="activeTab === 'favorites'">
        <div class="line">
          <span class="label">{{ T.filterSinger }}</span>
          <button class="chip" :class="{ active: !selectedSinger }" @click="selectedSinger = ''">{{ T.all }}</button>
          <button
            v-for="name in singerTags"
            :key="name"
            class="chip"
            :class="{ active: selectedSinger === name }"
            @click="selectedSinger = name"
          >
            {{ name }}
          </button>
        </div>
        <div class="line">
          <span class="label">{{ T.filterCategory }}</span>
          <button class="chip" :class="{ active: !selectedCategory }" @click="selectedCategory = ''">{{ T.all }}</button>
          <button
            v-for="name in categoryTags"
            :key="name"
            class="chip"
            :class="{ active: selectedCategory === name }"
            @click="selectedCategory = name"
          >
            {{ name }}
          </button>
          <button class="reset" @click="resetFilters">{{ T.resetFilter }}</button>
        </div>
      </section>

      <section class="quick-filter" v-if="activeTab === 'reports'">
        <div class="line">
          <span class="label">{{ T.reportStatus }}</span>
          <button class="chip" :class="{ active: !selectedReportStatus }" @click="selectedReportStatus = ''">{{ T.all }}</button>
          <button class="chip" :class="{ active: selectedReportStatus === 'pending' }" @click="selectedReportStatus = 'pending'">{{ T.reportPending }}</button>
          <button class="chip" :class="{ active: selectedReportStatus === 'approved' }" @click="selectedReportStatus = 'approved'">已通过</button>
          <button class="chip" :class="{ active: selectedReportStatus === 'rejected' }" @click="selectedReportStatus = 'rejected'">已驳回</button>
          <button class="reset" @click="resetFilters">{{ T.resetFilter }}</button>
        </div>
      </section>

      <section v-if="activeTab === 'profile'" class="profile-card">
        <el-form label-position="top" class="profile-form">
          <el-form-item :label="T.profileAccount">
            <el-input v-model="profile.yonghuzhanghao" disabled />
          </el-form-item>
          <el-form-item :label="T.profileName">
            <el-input v-model="profile.yonghuxingming" />
          </el-form-item>
          <el-form-item :label="T.profileGender">
            <el-select v-model="profile.xingbie" style="width: 100%">
              <el-option label="男" value="男" />
              <el-option label="女" value="女" />
            </el-select>
          </el-form-item>
          <el-form-item :label="T.profileAge">
            <el-input v-model="profile.nianling" />
          </el-form-item>
          <el-form-item :label="T.profilePhone">
            <el-input v-model="profile.lianxidianhua" />
          </el-form-item>
          <label class="upload-item avatar">
            <span>{{ T.profileAvatar }}</span>
            <input type="file" accept="image/*" @change="pickProfileAvatar" />
            <em>{{ profile.touxiang || T.notUploaded }}</em>
          </label>
        </el-form>
      </section>

      <section v-else class="table-wrap">
        <table>
          <thead>
            <tr v-if="activeTab !== 'reports'">
              <th>#</th>
              <th>{{ T.colTitle }}</th>
              <th>{{ T.colAlbum }}</th>
              <th>{{ activeTab === 'favorites' ? T.colLike : T.colAction }}</th>
              <th>{{ T.colDuration }}</th>
              <th v-if="activeTab === 'works'">{{ T.auditStatus }}</th>
              <th>{{ activeTab === 'favorites' ? T.colFavoriteTime : T.colPublishTime }}</th>
            </tr>
            <tr v-else>
              <th>#</th>
              <th>{{ T.reportTarget }}</th>
              <th>{{ T.reportReason }}</th>
              <th>{{ T.reportType }}</th>
              <th>{{ T.reportStatus }}</th>
              <th>{{ T.reportReply }}</th>
              <th>{{ T.reportTime }}</th>
            </tr>
          </thead>
          <tbody>
            <template v-if="activeTab !== 'reports'">
              <tr v-for="(item, index) in filteredRows" :key="item.id" @dblclick="playOne(item)">
                <td>{{ String(index + 1).padStart(2, "0") }}</td>
                <td class="song-col" @click="goSong(item.id)">
                  <img :src="coverUrl(item.shipinfengmian)" alt="cover" />
                  <div>
                    <strong>{{ item.yinlemingcheng }}</strong>
                    <p>{{ displayNameFor(item) || T.unknownSinger }}</p>
                  </div>
                </td>
                <td>{{ item.categories || T.singleText }}</td>
                <td>
                  <button v-if="activeTab === 'favorites'" class="heart" @click.stop="toggleFavorite(item)">{{ T.remove }}</button>
                  <div v-else class="work-actions">
                    <button class="heart" @click.stop="openPublishDialog(item)">{{ T.edit }}</button>
                    <button class="heart" @click.stop="deleteMySong(item)">{{ T.delete }}</button>
                  </div>
                </td>
                <td>{{ durationText(item.id) }}</td>
                <td v-if="activeTab === 'works'">
                  <span class="status-pill" :class="auditStatusClass(item.audit_status)">
                    {{ auditStatusText(item.audit_status) }}
                  </span>
                </td>
                <td>{{ formatDate(activeTab === "favorites" ? item.favoriteAddtime : item.fabushijian || item.addtime) }}</td>
              </tr>
            </template>
            <template v-else>
              <tr v-for="(item, index) in filteredReports" :key="item.id">
                <td>{{ String(index + 1).padStart(2, "0") }}</td>
                <td>{{ reportTargetText(item) }}</td>
                <td>{{ item.jubaoyuanyin }}</td>
                <td>{{ reportTypeText(item) }}</td>
                <td>{{ reportStatusText(item.sfsh) }}</td>
                <td>{{ item.shhf || T.reportNoReply }}</td>
                <td>{{ formatDate(item.addtime) }}</td>
              </tr>
            </template>
            <tr v-if="emptyRow">
              <td :colspan="emptyColspan" class="empty">{{ emptyText }}</td>
            </tr>
          </tbody>
        </table>
      </section>

      <el-dialog v-model="publishDialogVisible" :title="editingSongId ? T.editSong : T.publishSong" width="640px" destroy-on-close>
        <el-form label-position="top" class="publish-form">
          <el-form-item :label="T.formTitle">
            <el-input v-model="publishForm.yinlemingcheng" :placeholder="T.formTitlePlaceholder" />
          </el-form-item>
          <el-form-item :label="T.formCategory">
            <el-select v-model="publishForm.categories" style="width: 100%" :placeholder="T.formCategoryPlaceholder">
              <el-option v-for="item in categories" :key="item.name" :label="item.name" :value="item.name" />
            </el-select>
          </el-form-item>
          <el-form-item :label="T.formArea">
            <el-select v-model="publishForm.quyu" style="width: 100%" :placeholder="T.formAreaPlaceholder">
              <el-option :label="T.areaMainland" :value="T.areaMainland" />
              <el-option :label="T.areaHongKong" :value="T.areaHongKong" />
              <el-option :label="T.areaTaiwan" :value="T.areaTaiwan" />
              <el-option :label="T.areaJapanKorea" :value="T.areaJapanKorea" />
              <el-option :label="T.areaEuropeUsa" :value="T.areaEuropeUsa" />
            </el-select>
          </el-form-item>
          <el-form-item :label="T.formDate">
            <el-date-picker
              v-model="publishForm.fabushijian"
              type="date"
              value-format="YYYY-MM-DD"
              format="YYYY 年 MM 月 DD 日"
              style="width: 100%"
            />
          </el-form-item>
          <el-form-item :label="T.formIntro">
            <el-input v-model="publishForm.jianjie" type="textarea" :rows="3" />
          </el-form-item>
          <div class="rights-grid">
            <el-form-item :label="T.formOriginalClaim">
              <el-select v-model="publishForm.original_claim" style="width: 100%">
                <el-option :label="T.claimOriginal" value="original" />
                <el-option :label="T.claimCover" value="cover" />
                <el-option :label="T.claimAuthorized" value="authorized" />
              </el-select>
            </el-form-item>
            <el-form-item :label="T.formLicenseType">
              <el-select v-model="publishForm.license_type" style="width: 100%">
                <el-option :label="T.licenseOriginal" value="original" />
                <el-option :label="T.licenseCc" value="cc" />
                <el-option :label="T.licenseAuthorized" value="authorized" />
                <el-option :label="T.licenseExclusive" value="exclusive" />
                <el-option :label="T.licenseNonexclusive" value="nonexclusive" />
              </el-select>
            </el-form-item>
          </div>
          <el-form-item :label="T.formLicenseExpire">
            <el-date-picker
              v-model="publishForm.license_expire_time"
              type="date"
              value-format="YYYY-MM-DD"
              format="YYYY 年 MM 月 DD 日"
              style="width: 100%"
              :placeholder="T.formLicenseExpirePlaceholder"
            />
          </el-form-item>
          <el-form-item :label="T.formCopyright">
            <el-input
              v-model="publishForm.copyright_statement"
              type="textarea"
              :rows="2"
              :placeholder="T.formCopyrightPlaceholder"
              maxlength="500"
              show-word-limit
            />
          </el-form-item>
          <div class="upload-row">
            <label class="upload-item">
              <span>{{ T.formCover }}</span>
              <input type="file" accept="image/*" @change="pickFile($event, 'cover')" />
              <em>{{ publishForm.shipinfengmian || T.notUploaded }}</em>
            </label>
            <label class="upload-item">
              <span>{{ T.formSong }}</span>
              <input type="file" accept="audio/*,video/*,.flac,.mp3,.wav,.ogg,.aac,.mp4,.webm" @change="pickFile($event, 'song')" />
              <em>{{ publishForm.yinleshipin || T.notUploaded }}</em>
            </label>
            <label class="upload-item">
              <span>{{ T.formLyric }}</span>
              <input type="file" accept=".txt,.lrc,.larc,text/plain" @change="pickFile($event, 'lyric')" />
              <em>{{ publishForm.geci || T.notUploaded }}</em>
            </label>
          </div>
        </el-form>
        <template #footer>
          <el-button @click="publishDialogVisible = false">{{ T.cancel }}</el-button>
          <el-button type="primary" :loading="publishing" @click="submitPublish">
            {{ editingSongId ? T.confirmEdit : T.confirmPublish }}
          </el-button>
        </template>
      </el-dialog>

      <el-dialog v-model="notificationVisible" :title="T.messageCenter" width="720px" destroy-on-close>
        <div class="notification-toolbar">
          <button class="notification-toolbar-btn" type="button" :disabled="!notificationCount" @click="markAllNotificationsRead">
            {{ T.markAllRead }}
          </button>
          <button class="notification-toolbar-btn" type="button" @click="hideReadNotifications = !hideReadNotifications">
            {{ hideReadNotifications ? T.showRead : T.hideRead }}
          </button>
        </div>

        <div class="notification-list" v-loading="notificationLoading">
          <article
            v-for="item in visibleNotifications"
            :key="item.notificationKey"
            class="notification-item"
            :class="{ read: item.read }"
            @click="markNotificationRead(item)"
          >
            <div class="notification-dot"></div>
            <div class="notification-main">
              <strong>{{ item.title }}</strong>
              <p>{{ item.description }}</p>
              <span>{{ item.addtime }}</span>
            </div>
            <button v-if="item.songId" class="notification-link" @click.stop="openNotificationSong(item)">查看作品</button>
          </article>
          <div v-if="!visibleNotifications.length && !notificationLoading" class="notification-empty">{{ T.notificationEmpty }}</div>
        </div>
      </el-dialog>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRouter } from "vue-router";
import { ElMessage, ElMessageBox } from "element-plus";

import base from "@/utils/base";
import http from "@/utils/http";
import storage from "@/utils/storage";
import { syncCurrentTrack } from "@/store/playerStore";
import { clearAuthStorage, isFrontGuestMode, notifyAuthChanged, readAuthState } from "@/utils/auth";
import { playTrack, setPlaylist } from "@/store/playerStore";

const T = {
  brand: "\u539f\u521b\u97f3\u4e50\u5e73\u53f0",
  creatorCenter: "\u521b\u4f5c\u8005\u4e2d\u5fc3",
  myTitle: "\u6211\u7684",
  myLiked: "\u6211\u559c\u6b22\u7684\u97f3\u4e50",
  myWorks: "\u6211\u7684\u4f5c\u54c1",
  myReports: "\u6211\u7684\u4e3e\u62a5",
  myProfile: "\u4e2a\u4eba\u8d44\u6599",
  searchPlaceholder: "\u641c\u7d22\u97f3\u4e50 / \u6b4c\u5355 / \u6b4c\u624b",
  search: "\u641c\u7d22",
  clearSearch: "\u6e05\u7a7a",
  playAll: "\u64ad\u653e\u5168\u90e8",
  messageCenter: "\u6d88\u606f\u901a\u77e5",
  notificationEmpty: "\u6682\u65e0\u65b0\u6d88\u606f",
  markAllRead: "\u5168\u90e8\u5df2\u8bfb",
  hideRead: "\u9690\u85cf\u5df2\u8bfb",
  showRead: "\u663e\u793a\u5df2\u8bfb",
  filterSinger: "\u6309\u6b4c\u624b",
  filterCategory: "\u6309\u5206\u7c7b",
  all: "\u5168\u90e8",
  resetFilter: "\u91cd\u7f6e\u7b5b\u9009",
  colTitle: "\u6807\u9898",
  colAlbum: "\u4e13\u8f91",
  colLike: "\u559c\u6b22",
  colAction: "\u64cd\u4f5c",
  colDuration: "\u65f6\u957f",
  colFavoriteTime: "\u6536\u85cf\u65f6\u95f4",
  colPublishTime: "\u53d1\u5e03\u65f6\u95f4",
  auditStatus: "审核状态",
  auditPending: "待审核",
  auditApproved: "已通过",
  auditRejected: "已驳回",
  unknownSinger: "\u672a\u77e5\u6b4c\u624b",
  singleText: "\u5355\u66f2",
  remove: "\u79fb\u9664",
  delete: "\u5220\u9664",
  edit: "\u7f16\u8f91",
  myPlaylist: "\u6211\u7684\u6b4c\u5355",
  createdNow: "\u521a\u521a\u521b\u5efa",
  createdSuffix: "\u521b\u5efa",
  removedMsg: "\u5df2\u4ece\u6211\u559c\u6b22\u4e2d\u79fb\u9664",
  deletedMsg: "\u5df2\u5220\u9664\u4f5c\u54c1",
  emptyFavorite: "\u6682\u65e0\u7b26\u5408\u6761\u4ef6\u7684\u6536\u85cf\u6b4c\u66f2\u3002",
  emptyWorks: "\u8fd8\u6ca1\u6709\u53d1\u5e03\u4f5c\u54c1\uff0c\u53ef\u4ee5\u5148\u4e0a\u4f20\u4e00\u9996\u3002",
  emptyReports: "\u6682\u65e0\u4e3e\u62a5\u8bb0\u5f55\u3002",
  publishSong: "\u53d1\u5e03\u4f5c\u54c1",
  editSong: "\u7f16\u8f91\u4f5c\u54c1",
  formTitle: "\u97f3\u4e50\u540d\u79f0",
  formTitlePlaceholder: "\u8bf7\u8f93\u5165\u4f5c\u54c1\u540d\u79f0",
  formCategory: "\u97f3\u4e50\u5206\u7c7b",
  formCategoryPlaceholder: "\u8bf7\u9009\u62e9\u5206\u7c7b",
  formArea: "\u533a\u57df",
  formAreaPlaceholder: "\u8bf7\u9009\u62e9\u533a\u57df",
  formDate: "\u53d1\u5e03\u65f6\u95f4",
  formIntro: "\u7b80\u4ecb\uff08\u9009\u586b\uff09",
  formOriginalClaim: "原创声明",
  formLicenseType: "授权类型",
  formLicenseExpire: "授权到期",
  formLicenseExpirePlaceholder: "长期有效可不填",
  formCopyright: "版权说明",
  formCopyrightPlaceholder: "请说明作品来源、授权情况或原创承诺",
  claimOriginal: "本人原创",
  claimCover: "翻唱/改编",
  claimAuthorized: "已获授权",
  licenseOriginal: "原创自有版权",
  licenseCc: "CC 授权",
  licenseAuthorized: "授权使用",
  licenseExclusive: "独家授权",
  licenseNonexclusive: "非独家授权",
  formCover: "\u5c01\u9762\u4e0a\u4f20",
  formSong: "\u4f5c\u54c1\u6587\u4ef6",
  formLyric: "\u6b4c\u8bcd\u6587\u4ef6",
  notUploaded: "\u672a\u4e0a\u4f20",
  cancel: "\u53d6\u6d88",
  confirmPublish: "\u786e\u8ba4\u53d1\u5e03",
  confirmEdit: "\u786e\u8ba4\u4fdd\u5b58",
  publishSuccess: "作品已提交审核",
  updateSuccess: "作品修改已提交审核",
  publishMissing: "\u8bf7\u586b\u5199\u6807\u9898\u3001\u5206\u7c7b\u5e76\u4e0a\u4f20\u4f5c\u54c1\u6587\u4ef6",
  uploadFailed: "\u6587\u4ef6\u4e0a\u4f20\u5931\u8d25",
  areaMainland: "\u5185\u5730",
  areaHongKong: "\u9999\u6e2f",
  areaTaiwan: "\u53f0\u6e7e",
  areaJapanKorea: "\u65e5\u97e9",
  areaEuropeUsa: "\u6b27\u7f8e",
  reportTarget: "\u88ab\u4e3e\u62a5\u5bf9\u8c61",
  reportReason: "\u4e3e\u62a5\u539f\u56e0",
  reportType: "\u4e3e\u62a5\u7c7b\u578b",
  reportStatus: "\u5ba1\u6838\u72b6\u6001",
  reportReply: "\u5ba1\u6838\u56de\u590d",
  reportTime: "\u63d0\u4ea4\u65f6\u95f4",
  reportPending: "\u5f85\u5ba1\u6838",
  reportNoReply: "\u6682\u65e0\u56de\u590d",
  reportTypeSong: "\u4f5c\u54c1\u4e3e\u62a5",
  reportTypeComment: "\u8bc4\u8bba\u4e3e\u62a5",
  reportCommentTarget: "\u8bc4\u8bba\uff1a",
  profileAccount: "\u7528\u6237\u8d26\u53f7",
  profileName: "\u7528\u6237\u59d3\u540d",
  profileGender: "\u6027\u522b",
  profileAge: "\u5e74\u9f84",
  profilePhone: "\u8054\u7cfb\u7535\u8bdd",
  profileAvatar: "\u5934\u50cf\u4e0a\u4f20",
  saveProfile: "\u4fdd\u5b58\u8d44\u6599",
  profileSaved: "\u4e2a\u4eba\u8d44\u6599\u5df2\u4fdd\u5b58",
};

const router = useRouter();
const baseUrl = base.get().url;

const activeTab = ref("favorites");
const favoriteRows = ref([]);
const workRows = ref([]);
const reportRows = ref([]);
const categories = ref([]);
const durationMap = ref({});
const keyword = ref("");
const searchDraft = ref("");
const submittedKeyword = ref("");
const selectedSinger = ref("");
const selectedCategory = ref("");
const selectedReportStatus = ref("");
const publishDialogVisible = ref(false);
const publishing = ref(false);
const editingSongId = ref(null);
const notificationVisible = ref(false);
const notificationLoading = ref(false);
const notifications = ref([]);
const notificationCount = ref(0);
const hideReadNotifications = ref(false);

const profile = reactive({
  id: "",
  yonghuzhanghao: "",
  yonghuxingming: "",
  touxiang: "",
  xingbie: "",
  nianling: "",
  lianxidianhua: "",
  mima: "",
});

const publishForm = reactive({
  yinlemingcheng: "",
  categories: "",
  quyu: T.areaMainland,
  fabushijian: todayDate(),
  jianjie: "",
  shipinfengmian: "",
  yinleshipin: "",
  geci: "",
  copyright_statement: "",
  license_type: "original",
  license_expire_time: "",
  original_claim: "original",
});

function todayDate() {
  const date = new Date();
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function hasUserSession() {
  if (isFrontGuestMode()) {
    return false;
  }
  const authState = readAuthState();
  return !!authState.token && authState.sessionTable === "users";
}

function resetCreatorState() {
  favoriteRows.value = [];
  workRows.value = [];
  reportRows.value = [];
  notifications.value = [];
  notificationCount.value = 0;
  setPlaylist([], { keepCurrent: false });
}

function redirectToLogin() {
  clearAuthStorage();
  notifyAuthChanged();
  resetCreatorState();
  router.replace({ path: "/login", query: { redirect: "/creator" } });
}

const currentUserDisplayName = computed(() =>
  normalizedText(profile.yonghuxingming) || normalizedText(profile.yonghuzhanghao) || normalizedText(storage.get("adminName")) || T.myPlaylist
);
const userName = computed(() => currentUserDisplayName.value);
const rows = computed(() => {
  if (activeTab.value === "favorites") return favoriteRows.value;
  if (activeTab.value === "works") return workRows.value;
  return reportRows.value;
});
const singerTags = computed(() =>
  Array.from(new Set(favoriteRows.value.map((item) => displayNameFor(item)).filter(Boolean))).slice(0, 12)
);
const categoryTags = computed(() =>
  Array.from(new Set(favoriteRows.value.map((item) => item.categories).filter(Boolean))).slice(0, 12)
);
const filteredRows = computed(() => {
  const key = submittedKeyword.value.trim().toLowerCase();
  if (activeTab.value === "reports") {
    return reportRows.value.filter((item) => {
      const song = String(item.yinlemingcheng || "").toLowerCase();
      const reason = String(item.jubaoyuanyin || "").toLowerCase();
      const status = reportStatusText(item.sfsh).toLowerCase();
      const reportStatusMatch = !selectedReportStatus.value || String(item.sfsh || "") === selectedReportStatus.value;
      return reportStatusMatch && (!key || song.includes(key) || reason.includes(key) || status.includes(key));
    });
  }

  return rows.value.filter((item) => {
    const title = String(item.yinlemingcheng || "").toLowerCase();
    const singer = displayNameFor(item);
    const album = String(item.categories || "");
    const keyMatch = !key || title.includes(key) || singer.toLowerCase().includes(key) || album.toLowerCase().includes(key);
    if (activeTab.value !== "favorites") {
      return keyMatch;
    }
    const singerMatch = !selectedSinger.value || singer === selectedSinger.value;
    const categoryMatch = !selectedCategory.value || album === selectedCategory.value;
    return keyMatch && singerMatch && categoryMatch;
  });
});
const listCover = computed(() => {
  if (activeTab.value === "profile") return profile.touxiang || "";
  return filteredRows.value[0]?.shipinfengmian || rows.value[0]?.shipinfengmian || "";
});
const currentTitle = computed(() => {
  if (activeTab.value === "favorites") return T.myLiked;
  if (activeTab.value === "works") return T.myWorks;
  if (activeTab.value === "reports") return T.myReports;
  return T.myProfile;
});
const createdText = computed(() => {
  if (activeTab.value === "profile") {
    return `${T.profileName}：${currentUserDisplayName.value || "-"}`;
  }
  const value = rows.value[0]?.favoriteAddtime || rows.value[0]?.addtime;
  if (!value) return T.createdNow;
  return `${String(value).slice(0, 10)} ${T.createdSuffix}`;
});
const emptyText = computed(() => {
  if (activeTab.value === "favorites") return T.emptyFavorite;
  if (activeTab.value === "works") return T.emptyWorks;
  return T.emptyReports;
});
const emptyRow = computed(() => activeTab.value !== "profile" && filteredRows.value.length === 0);
const emptyColspan = computed(() => (activeTab.value === "favorites" ? 6 : 7));
const filteredReports = computed(() => (activeTab.value === "reports" ? filteredRows.value : []));
const visibleNotifications = computed(() =>
  hideReadNotifications.value ? notifications.value.filter((item) => !item.read) : notifications.value
);

function resetFilters() {
  selectedSinger.value = "";
  selectedCategory.value = "";
  selectedReportStatus.value = "";
  keyword.value = "";
  searchDraft.value = "";
  submittedKeyword.value = "";
}

function submitSearch() {
  const nextKeyword = searchDraft.value.trim();
  keyword.value = nextKeyword;
  submittedKeyword.value = nextKeyword;
}

function clearSearch() {
  keyword.value = "";
  searchDraft.value = "";
  submittedKeyword.value = "";
}

function openPublishDialog(song = null) {
  resetPublishForm();
  if (song) {
    editingSongId.value = song.id;
    publishForm.yinlemingcheng = song.yinlemingcheng || "";
    publishForm.categories = song.categories || "";
    publishForm.quyu = song.quyu || T.areaMainland;
    publishForm.fabushijian = song.fabushijian ? String(song.fabushijian).slice(0, 10) : todayDate();
    publishForm.jianjie = song.jianjie || "";
    publishForm.shipinfengmian = song.shipinfengmian || "";
    publishForm.yinleshipin = song.yinleshipin || "";
    publishForm.geci = song.geci || "";
    publishForm.copyright_statement = song.copyright_statement || "";
    publishForm.license_type = song.license_type || "original";
    publishForm.license_expire_time = song.license_expire_time ? String(song.license_expire_time).slice(0, 10) : "";
    publishForm.original_claim = song.original_claim || "original";
  } else {
    editingSongId.value = null;
  }
  publishDialogVisible.value = true;
}

function resetPublishForm() {
  publishForm.yinlemingcheng = "";
  publishForm.categories = "";
  publishForm.quyu = T.areaMainland;
  publishForm.fabushijian = todayDate();
  publishForm.jianjie = "";
  publishForm.shipinfengmian = "";
  publishForm.yinleshipin = "";
  publishForm.geci = "";
  publishForm.copyright_statement = "";
  publishForm.license_type = "original";
  publishForm.license_expire_time = "";
  publishForm.original_claim = "original";
}

function asset(value) {
  return value ? `${baseUrl}${value}` : "";
}

function coverUrl(value) {
  return value ? `${baseUrl}${value}` : "data:image/gif;base64,R0lGODlhAQABAAAAACw=";
}

function formatDuration(value) {
  const duration = Number(value);
  if (!Number.isFinite(duration) || duration <= 0) return "--:--";
  const min = Math.floor(duration / 60);
  const sec = Math.floor(duration % 60);
  return `${String(min).padStart(2, "0")}:${String(sec).padStart(2, "0")}`;
}

function formatDate(value) {
  return value ? String(value).slice(0, 19) : "--";
}

function normalizedText(value) {
  return String(value || "").trim();
}

function displayNameFor(item) {
  if (activeTab.value === "works") {
    return currentUserDisplayName.value;
  }
  const itemUserId = Number(item?.userid || 0);
  const profileUserId = Number(profile.id || 0);
  if (itemUserId && profileUserId && itemUserId === profileUserId) {
    return currentUserDisplayName.value;
  }
  return normalizedText(item?.yonghuxingming) || normalizedText(item?.yonghuzhanghao);
}

function reportTypeText(item) {
  return item?.reporttype === "comment" ? T.reportTypeComment : T.reportTypeSong;
}

function reportStatusText(status) {
  if (status === "approved" || status === "\u662f" || status === "\u901a\u8fc7") return "已通过";
  if (status === "rejected" || status === "\u4e0d\u901a\u8fc7") return "已驳回";
  return T.reportPending;
}

function auditStatusText(status) {
  if (status === "approved") return T.auditApproved;
  if (status === "rejected") return T.auditRejected;
  return T.auditPending;
}

function auditStatusClass(status) {
  if (status === "approved") return "approved";
  if (status === "rejected") return "rejected";
  return "pending";
}

function reportTargetText(item) {
  if (item?.reporttype === "comment") {
    const commentText = String(item?.shipinjianjie || "").trim();
    return `${T.reportCommentTarget}${commentText || item?.yinlemingcheng || "--"}`;
  }
  return item?.yinlemingcheng || "--";
}

function durationText(songId) {
  return durationMap.value[songId] || "--:--";
}

function goSong(id) {
  const song = [...favoriteRows.value, ...workRows.value]
    .find((item) => Number(item?.id || 0) === Number(id || 0));
  if (song?.yinleshipin) {
    syncCurrentTrack(song, [...favoriteRows.value, ...workRows.value], { autoplay: false });
  }
  router.push(`/song/${id}`);
}

async function probeDuration(song) {
  return new Promise((resolve) => {
    if (!song?.yinleshipin) {
      resolve("--:--");
      return;
    }
    const audio = new Audio();
    audio.preload = "metadata";
    audio.src = asset(song.yinleshipin);

    const onDone = (value) => {
      audio.removeEventListener("loadedmetadata", onLoad);
      audio.removeEventListener("error", onError);
      resolve(value);
    };
    const onLoad = () => onDone(formatDuration(audio.duration));
    const onError = () => onDone("--:--");
    audio.addEventListener("loadedmetadata", onLoad);
    audio.addEventListener("error", onError);
  });
}

async function hydrateDurations(list) {
  const map = { ...durationMap.value };
  const targets = list.slice(0, 80);
  await Promise.all(
    targets.map(async (song) => {
      map[song.id] = await probeDuration(song);
    })
  );
  durationMap.value = map;
}

async function loadCategories() {
  const { data } = await http({ url: "/api/public/categories", method: "get" });
  categories.value = data?.data || [];
}

async function loadFavorites() {
  const { data } = await http({ url: "/api/user/music/favorites/songs", method: "get" });
  favoriteRows.value = data?.data || [];
  await hydrateDurations(favoriteRows.value);
}

async function loadMySongs() {
  const { data } = await http({ url: "/api/user/music/my-songs", method: "get" });
  workRows.value = data?.data || [];
  await hydrateDurations(workRows.value);
}

async function loadMyReports() {
  const { data } = await http({ url: "/api/user/music/my-reports", method: "get" });
  reportRows.value = data?.data || [];
}

async function loadProfile() {
  const { data } = await http({ url: "/users/session", method: "get" });
  Object.assign(profile, data?.data || {});
  const name = normalizedText(profile.yonghuxingming) || normalizedText(profile.yonghuzhanghao);
  if (name) {
    storage.set("adminName", name);
  }
}

function syncNotificationCount() {
  notificationCount.value = notifications.value.filter((item) => !item.read).length;
  window.dispatchEvent(new CustomEvent("notifications-changed", { detail: { count: notificationCount.value } }));
}

function applyNotificationReadState(list, readKeys = []) {
  const readSet = new Set(readKeys || []);
  return list.map((item) => {
    const notificationKey = `${item.type}-${item.sourceId}-${item.addtime || ""}`;
    return {
      ...item,
      notificationKey,
      read: readSet.has(notificationKey),
    };
  });
}

async function markNotificationRead(item) {
  if (!item || item.read) return;
  const { data } = await http({
    url: "/api/user/music/notifications/read",
    method: "post",
    data: { notificationKey: item.notificationKey },
  });
  if (data?.code !== 0) return;
  item.read = true;
  syncNotificationCount();
}

async function markAllNotificationsRead() {
  if (!notifications.value.length) return;
  const { data } = await http({
    url: "/api/user/music/notifications/read-all",
    method: "post",
    data: { notificationKeys: notifications.value.map((item) => item.notificationKey) },
  });
  if (data?.code !== 0) return;
  notifications.value.forEach((item) => {
    item.read = true;
  });
  syncNotificationCount();
}

async function openNotificationSong(item) {
  await markNotificationRead(item);
  if (item?.songId) {
    notificationVisible.value = false;
    goSong(item.songId);
  }
}

function formatNotification(item) {
  const actor = item.actor || "有用户";
  const songName = item.songName || "你的作品";
  if (item.type === "comment_song") {
    return {
      ...item,
      title: `${actor}评论了你的作品`,
      description: `${songName}：${item.content || "有新的评论"}`,
    };
  }
  if (item.type === "like_song") {
    return {
      ...item,
      title: `${actor}点赞了你的作品`,
      description: `《${songName}》收到新的点赞`,
    };
  }
  if (item.type === "favorite_song") {
    return {
      ...item,
      title: `${actor}收藏了你的作品`,
      description: `《${songName}》被加入收藏`,
    };
  }
  if (item.type === "like_comment") {
    return {
      ...item,
      title: `${actor}点赞了你的评论`,
      description: item.targetContent || "你的评论收到新的点赞",
    };
  }
  if (item.type === "report_song") {
    return {
      ...item,
      title: "你的作品被举报",
      description: `《${songName}》：${item.reason || "未填写举报原因"}`,
    };
  }
  if (item.type === "report_comment") {
    return {
      ...item,
      title: "你的评论被举报",
      description: item.reason || item.targetContent || "你的评论收到新的举报",
    };
  }
  return {
    ...item,
    title: `${actor}回复了你的评论`,
    description: item.content || item.targetContent || "你的评论有新的回复",
  };
}

async function loadNotifications() {
  notificationLoading.value = true;
  try {
    const [{ data: notificationResp }, { data: readStateResp }] = await Promise.all([
      http({ url: "/api/user/music/notifications", method: "get" }),
      http({ url: "/api/user/music/notifications/read-state", method: "get" }),
    ]);
    const payload = notificationResp?.data || {};
    const readKeys = readStateResp?.data?.keys || [];
    notifications.value = applyNotificationReadState((payload.list || []).map(formatNotification), readKeys);
    syncNotificationCount();
  } finally {
    notificationLoading.value = false;
  }
}

async function openNotificationDialog() {
  notificationVisible.value = true;
  await loadNotifications();
}

async function reloadCurrentTab() {
  if (activeTab.value === "favorites") {
    await loadFavorites();
    return;
  }
  if (activeTab.value === "works") {
    await loadMySongs();
    return;
  }
  if (activeTab.value === "reports") {
    await loadMyReports();
    return;
  }
  await loadProfile();
}

function playAll() {
  if (!(activeTab.value === "favorites" || activeTab.value === "works")) return;
  if (!filteredRows.value.length) return;
  setPlaylist(filteredRows.value, { keepCurrent: false });
  playTrack(filteredRows.value[0], filteredRows.value);
}

function playOne(item) {
  playTrack(item, filteredRows.value);
}

async function toggleFavorite(item) {
  try {
    await ElMessageBox.confirm("确认将这首歌从我喜欢中移除吗？", "提示", {
      confirmButtonText: "移除",
      cancelButtonText: "取消",
      type: "warning",
    });
  } catch {
    return;
  }
  await http({ url: `/api/user/music/songs/${item.id}/favorite`, method: "post" });
  favoriteRows.value = favoriteRows.value.filter((row) => row.id !== item.id);
  const map = { ...durationMap.value };
  delete map[item.id];
  durationMap.value = map;
  ElMessage.success(T.removedMsg);
}

async function deleteMySong(item) {
  try {
    await ElMessageBox.confirm("确认删除这首作品吗？删除后不可恢复。", "提示", {
      confirmButtonText: "删除",
      cancelButtonText: "取消",
      type: "warning",
    });
  } catch {
    return;
  }
  await http({ url: `/api/user/music/my-songs/${item.id}/delete`, method: "post" });
  workRows.value = workRows.value.filter((row) => row.id !== item.id);
  const map = { ...durationMap.value };
  delete map[item.id];
  durationMap.value = map;
  ElMessage.success(T.deletedMsg);
}

async function uploadFile(file) {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await http({
    url: "/file/upload",
    method: "post",
    data: formData,
    headers: { "Content-Type": "multipart/form-data" },
    timeout: 10 * 60 * 1000,
  });
  if (data?.code !== 0 || !data?.file) {
    throw new Error(data?.msg || T.uploadFailed);
  }
  return {
    file: `upload/${data.file}`,
    cover: data.cover ? `upload/${data.cover}` : "",
  };
}

function readUint32Le(view, offset) {
  if (offset + 4 > view.byteLength) return null;
  return view.getUint32(offset, true);
}

function cleanMetadataTitle(value) {
  return String(value || "")
    .replace(/\0/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

function parseVorbisCommentTitle(buffer) {
  const view = new DataView(buffer);
  const decoder = new TextDecoder("utf-8");
  let offset = 0;
  const vendorLength = readUint32Le(view, offset);
  if (vendorLength == null) return "";
  offset += 4 + vendorLength;

  const commentCount = readUint32Le(view, offset);
  if (commentCount == null) return "";
  offset += 4;

  for (let index = 0; index < commentCount && offset < view.byteLength; index += 1) {
    const commentLength = readUint32Le(view, offset);
    if (commentLength == null) return "";
    offset += 4;
    if (offset + commentLength > view.byteLength) return "";

    const comment = decoder.decode(new Uint8Array(buffer, offset, commentLength));
    offset += commentLength;

    const splitAt = comment.indexOf("=");
    if (splitAt <= 0) continue;
    const key = comment.slice(0, splitAt).trim().toUpperCase();
    if (key !== "TITLE") continue;

    const title = cleanMetadataTitle(comment.slice(splitAt + 1));
    if (title) return title;
  }

  return "";
}

async function readFlacTitle(file) {
  if (!file || !/\.flac$/i.test(file.name || "")) return "";

  const decoder = new TextDecoder("utf-8");
  const marker = new Uint8Array(await file.slice(0, 4).arrayBuffer());
  if (marker.length !== 4 || decoder.decode(marker) !== "fLaC") return "";

  let offset = 4;
  for (let index = 0; index < 64 && offset + 4 <= file.size; index += 1) {
    const header = new Uint8Array(await file.slice(offset, offset + 4).arrayBuffer());
    if (header.length !== 4) return "";

    const isLastBlock = (header[0] & 0x80) !== 0;
    const blockType = header[0] & 0x7f;
    const blockLength = (header[1] << 16) | (header[2] << 8) | header[3];
    offset += 4;

    if (offset + blockLength > file.size) return "";
    if (blockType === 4) {
      const block = await file.slice(offset, offset + blockLength).arrayBuffer();
      return parseVorbisCommentTitle(block);
    }

    offset += blockLength;
    if (isLastBlock) break;
  }

  return "";
}

async function fillTitleFromSongFile(file) {
  if (publishForm.yinlemingcheng.trim()) return;
  try {
    const title = await readFlacTitle(file);
    if (title) {
      publishForm.yinlemingcheng = title;
    }
  } catch (error) {
    console.warn("Failed to read audio title metadata.", error);
  }
}

async function pickFile(event, field) {
  const file = event.target.files?.[0];
  if (!file) return;
  try {
    if (field === "song") {
      await fillTitleFromSongFile(file);
    }
    const uploaded = await uploadFile(file);
    const targetField = field === "cover" ? "shipinfengmian" : field === "song" ? "yinleshipin" : "geci";
    publishForm[targetField] = uploaded.file;
    if (field === "song" && uploaded.cover) {
      publishForm.shipinfengmian = uploaded.cover;
    }
    ElMessage.success(file.name);
  } catch (error) {
    const message = error?.response?.data?.msg || error?.message || T.uploadFailed;
    ElMessage.error(message);
  } finally {
    event.target.value = "";
  }
}

async function pickProfileAvatar(event) {
  const file = event.target.files?.[0];
  if (!file) return;
  try {
    const uploaded = await uploadFile(file);
    profile.touxiang = uploaded.file;
    ElMessage.success(file.name);
  } catch {
    ElMessage.error(T.uploadFailed);
  } finally {
    event.target.value = "";
  }
}

async function submitPublish() {
  if (!publishForm.yinlemingcheng || !publishForm.categories || !publishForm.yinleshipin) {
    ElMessage.warning(T.publishMissing);
    return;
  }
  publishing.value = true;
  try {
    if (editingSongId.value) {
      await http({
        url: `/api/user/music/my-songs/${editingSongId.value}/update`,
        method: "post",
        data: { ...publishForm },
      });
      ElMessage.success(T.updateSuccess);
    } else {
      await http({
        url: "/api/user/music/my-songs",
        method: "post",
        data: { ...publishForm },
      });
      ElMessage.success(T.publishSuccess);
    }
    publishDialogVisible.value = false;
    resetPublishForm();
    editingSongId.value = null;
    await loadMySongs();
    activeTab.value = "works";
  } finally {
    publishing.value = false;
  }
}

async function saveProfile() {
  await http({
    url: "/users/update",
    method: "post",
    data: { ...profile },
  });
  storage.set("adminName", profile.yonghuxingming || profile.yonghuzhanghao || storage.get("adminName"));
  ElMessage.success(T.profileSaved);
}

watch(rows, (value) => {
  if (activeTab.value === "favorites") {
    if (selectedSinger.value && !singerTags.value.includes(selectedSinger.value)) {
      selectedSinger.value = "";
    }
    if (selectedCategory.value && !categoryTags.value.includes(selectedCategory.value)) {
      selectedCategory.value = "";
    }
  } else if (!value.length) {
    clearSearch();
  }
});

watch(activeTab, (value) => {
  selectedReportStatus.value = "";
  clearSearch();
  if (value === "reports") {
    loadMyReports();
  }
});

watch(publishDialogVisible, (visible) => {
  if (!visible) {
    resetPublishForm();
    editingSongId.value = null;
  }
});

onMounted(async () => {
  if (!hasUserSession()) {
    redirectToLogin();
    return;
  }
  await Promise.all([loadCategories(), loadFavorites(), loadMySongs(), loadMyReports(), loadProfile()]);
  await loadNotifications();
});
</script>

<style scoped>
.creator {
  min-height: calc(100vh - 206px);
  background: #e8f0f3;
  display: grid;
  grid-template-columns: 230px 1fr;
}

.side {
  background: #d9e6eb;
  border-right: 1px solid #cad7dd;
  padding: 18px 14px;
}

.brand {
  font-size: 30px;
  font-weight: 700;
  color: #243847;
}

nav {
  margin-top: 24px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

nav a,
.tag {
  color: #3e5260;
  text-decoration: none;
  padding: 8px 10px;
  border-radius: 8px;
}

nav a.active,
.tag.active {
  background: #4fb4ff;
  color: #fff;
}

.mine {
  margin-top: 22px;
  padding-top: 16px;
  border-top: 1px solid #c6d4db;
}

.mine h4 {
  margin-bottom: 8px;
  color: #637985;
}

.mine .tag {
  display: block;
}

.panel {
  padding: 18px 24px 20px;
}

.panel-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
}

.panel-actions {
  display: flex;
  gap: 10px;
  align-items: center;
}

.panel-head:has(.panel-actions) .panel-actions {
  margin-left: auto;
}

.search-form {
  flex: 1;
  max-width: 560px;
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 240px;
}

.search {
  flex: 1;
  height: 38px;
  border: 1px solid #c7d6de;
  border-radius: 10px;
  background: #eef5f8;
  padding: 0 12px;
  outline: none;
  color: #334;
}

.search-btn {
  height: 38px;
  border: 0;
  border-radius: 10px;
  background: #d9e7ef;
  color: #264557;
  padding: 0 14px;
  cursor: pointer;
  white-space: nowrap;
}

.search-btn.primary {
  color: #fff;
  background: linear-gradient(135deg, #4fb4ff, #2f86d1);
}

.action-btn {
  height: 38px;
  border: 0;
  border-radius: 10px;
  background: #d9e7ef;
  color: #264557;
  padding: 0 16px;
  cursor: pointer;
}

.notify-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 18px;
  height: 18px;
  margin-left: 6px;
  padding: 0 5px;
  border-radius: 999px;
  color: #fff;
  background: #ff6b6b;
  font-size: 11px;
}

.action-btn.primary {
  background: linear-gradient(120deg, #66c2ff, #2f86d1);
  color: #fff;
}

.playlist {
  margin-top: 18px;
  display: grid;
  grid-template-columns: 210px 1fr;
  gap: 18px;
}

.playlist img {
  width: 210px;
  height: 210px;
  object-fit: cover;
  border-radius: 12px;
  box-shadow: 0 12px 24px rgba(21, 38, 51, 0.16);
}

.info h1 {
  margin-top: 4px;
  color: #173049;
  font-size: 48px;
}

.info p {
  margin-top: 10px;
  color: #60798b;
}

.ops {
  margin-top: 18px;
  display: flex;
  gap: 8px;
}

.ops button {
  height: 38px;
  border-radius: 10px;
  border: 0;
  cursor: pointer;
  padding: 0 16px;
  color: #22313f;
  background: #dae7ed;
}

.ops .main {
  color: #fff;
  background: linear-gradient(120deg, #66c2ff, #2f86d1);
}

.quick-filter {
  margin-top: 14px;
  border-radius: 10px;
  padding: 12px;
  background: #f4fafc;
  border: 1px solid #dae7ed;
}

.quick-filter .line {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.quick-filter .line + .line {
  margin-top: 10px;
}

.label {
  color: #486273;
  font-size: 13px;
}

.chip {
  border: 0;
  height: 28px;
  padding: 0 12px;
  border-radius: 14px;
  background: #e2edf2;
  color: #365263;
  cursor: pointer;
  font-size: 12px;
}

.chip.active {
  background: #4fb4ff;
  color: #fff;
}

.reset {
  margin-left: auto;
  border: 0;
  height: 28px;
  padding: 0 12px;
  border-radius: 14px;
  background: #d6e4ea;
  color: #3a5463;
  cursor: pointer;
  font-size: 12px;
}

.profile-card {
  margin-top: 18px;
  border-radius: 12px;
  padding: 18px;
  background: #f4fafc;
  border: 1px solid #d7e3e8;
}

.profile-form {
  max-width: 760px;
}

.table-wrap {
  margin-top: 18px;
  background: #f2f8fb;
  border: 1px solid #d7e3e8;
  border-radius: 12px;
  overflow: hidden;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  text-align: left;
  padding: 10px;
  border-bottom: 1px solid #dbe6eb;
  color: #2c4352;
}

tbody tr:hover {
  background: #e9f3f8;
}

.song-col {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.song-col img {
  width: 44px;
  height: 44px;
  border-radius: 6px;
  object-fit: cover;
}

.song-col strong {
  display: block;
  color: #1a3344;
}

.song-col p {
  margin-top: 4px;
  font-size: 12px;
  color: #688190;
}

.heart {
  border: 0;
  background: transparent;
  color: #2f86d1;
  font-size: 12px;
  cursor: pointer;
}

.work-actions {
  display: flex;
  gap: 8px;
}

.status-pill {
  display: inline-flex;
  align-items: center;
  min-width: 58px;
  justify-content: center;
  padding: 4px 9px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
  background: #fff6d6;
  color: #8a5a00;
}

.status-pill.approved {
  background: #dcfce7;
  color: #166534;
}

.status-pill.rejected {
  background: #fee2e2;
  color: #b91c1c;
}

.empty {
  text-align: center;
  color: #7890a0;
  padding: 26px 10px;
}

.publish-form :deep(.el-form-item) {
  margin-bottom: 14px;
}

.upload-row {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.rights-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.upload-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  border-radius: 10px;
  border: 1px dashed #ccd8e0;
  background: #f7fbfd;
  cursor: pointer;
}

.upload-item.avatar {
  margin-top: 6px;
  max-width: 240px;
}

.upload-item input {
  display: none;
}

.upload-item span {
  color: #274251;
  font-size: 13px;
  font-weight: 600;
}

.upload-item em {
  color: #6c8492;
  font-size: 12px;
  font-style: normal;
  word-break: break-all;
}

.notification-list {
  min-height: 240px;
  display: grid;
  gap: 12px;
}

.notification-toolbar {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-bottom: 14px;
}

.notification-toolbar-btn {
  height: 34px;
  border: 0;
  border-radius: 999px;
  padding: 0 14px;
  color: #28506a;
  background: #eef6fb;
  cursor: pointer;
}

.notification-toolbar-btn:disabled {
  cursor: not-allowed;
  opacity: 0.56;
}

.notification-item {
  display: grid;
  grid-template-columns: 10px 1fr auto;
  gap: 14px;
  align-items: start;
  padding: 14px 16px;
  border-radius: 14px;
  background: #f5fafc;
  border: 1px solid #dce8ee;
}

.notification-item.read {
  opacity: 0.72;
}

.notification-item.read .notification-dot {
  background: #b6c7d3;
}

.notification-dot {
  width: 10px;
  height: 10px;
  margin-top: 8px;
  border-radius: 50%;
  background: #4fb4ff;
}

.notification-main strong {
  color: #18384d;
}

.notification-main p {
  margin-top: 6px;
  color: #60798b;
  line-height: 1.7;
}

.notification-main span {
  display: inline-flex;
  margin-top: 8px;
  color: #8aa0af;
  font-size: 12px;
}

.notification-link {
  height: 34px;
  border: 0;
  border-radius: 999px;
  padding: 0 14px;
  color: #fff;
  background: linear-gradient(120deg, #66c2ff, #2f86d1);
  cursor: pointer;
}

.notification-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 220px;
  color: #7c93a2;
}

@media (max-width: 1100px) {
  .creator {
    grid-template-columns: 1fr;
  }

  .side {
    border-right: 0;
    border-bottom: 1px solid #cad7dd;
  }

  .playlist {
    grid-template-columns: 1fr;
  }

  .playlist img {
    width: min(280px, 100%);
    height: auto;
    aspect-ratio: 1 / 1;
  }
}

@media (max-width: 760px) {
  .panel {
    padding: 14px;
  }

  .panel-head {
    flex-direction: column;
  }

  .panel-actions {
    justify-content: flex-start;
    flex-wrap: wrap;
    margin-left: 0;
  }

  .search {
    max-width: none;
    width: 100%;
  }

  .info h1 {
    font-size: 34px;
  }

  .table-wrap {
    overflow-x: auto;
  }

  table {
    min-width: 760px;
  }

  .upload-row {
    grid-template-columns: 1fr;
  }

  .rights-grid {
    grid-template-columns: 1fr;
  }
}
</style>
