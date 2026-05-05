import { createRouter, createWebHashHistory } from "vue-router";

import { clearAuthStorage, isFrontGuestMode, notifyAuthChanged, readAuthState } from "@/utils/auth";

const PublicLayout = () => import("@/views/public/PublicLayout.vue");
const Discover = () => import("@/views/public/Discover.vue");
const ArticleDetail = () => import("@/views/public/ArticleDetail.vue");
const Playlists = () => import("@/views/public/Playlists.vue");
const SongDetail = () => import("@/views/public/SongDetail.vue");
const Artists = () => import("@/views/public/Artists.vue");
const CreatorCenter = () => import("@/views/public/CreatorCenter.vue");

const Center = () => import("@/views/center.vue");
const Home = () => import("@/views/home.vue");
const Index = () => import("@/views/index.vue");
const Login = () => import("@/views/login.vue");
const NotFound = () => import("@/views/404.vue");
const Register = () => import("@/views/register.vue");
const UpdatePassword = () => import("@/views/update-password.vue");

const Admins = () => import("@/views/modules/admins/list.vue");
const Articles = () => import("@/views/modules/articles/list.vue");
const Banners = () => import("@/views/modules/banners/list.vue");
const Categories = () => import("@/views/modules/categories/list.vue");
const Comments = () => import("@/views/modules/comments/list.vue");
const Interactions = () => import("@/views/modules/interactions/list.vue");
const Reports = () => import("@/views/modules/reports/list.vue");
const Songs = () => import("@/views/modules/songs/list.vue");
const Users = () => import("@/views/modules/users/list.vue");

const routes = [
  {
    path: "/",
    component: PublicLayout,
    children: [
      { path: "", redirect: "/discover" },
      { path: "/discover", name: "discover", component: Discover },
      { path: "/playlists", name: "playlists", component: Playlists },
      { path: "/artists", name: "artists", component: Artists },
      { path: "/song/:id", name: "songDetail", component: SongDetail },
      { path: "/articles/:id", name: "articleDetail", component: ArticleDetail },
      {
        path: "/creator",
        name: "creator",
        component: CreatorCenter,
        meta: { requiresAuth: true },
      },
    ],
  },
  {
    path: "/index",
    component: Index,
    meta: { requiresAuth: true },
    children: [
      { path: "", name: "home", component: Home, meta: { title: "center" } },
      { path: "/updatePassword", name: "updatePassword", component: UpdatePassword, meta: { title: "updatePassword" } },
      { path: "/center", name: "center", component: Center, meta: { title: "center" } },
      { path: "/admins", name: "admins", component: Admins },
      { path: "/articles", name: "articles", component: Articles },
      { path: "/banners", name: "banners", component: Banners },
      { path: "/categories", name: "categories", component: Categories },
      { path: "/comments", name: "comments", component: Comments },
      { path: "/interactions", name: "interactions", component: Interactions },
      { path: "/reports", name: "reports", component: Reports },
      { path: "/songs", name: "songs", component: Songs },
      { path: "/users", name: "users", component: Users },
    ],
  },
  { path: "/login", name: "login", component: Login, meta: { title: "login" } },
  { path: "/register", name: "register", component: Register, meta: { title: "register" } },
  { path: "/:pathMatch(.*)*", name: "notFound", component: NotFound },
];

const ADMIN_ROUTE_PREFIXES = [
  "/index",
  "/center",
  "/updatePassword",
  "/admins",
  "/articles",
  "/banners",
  "/categories",
  "/comments",
  "/interactions",
  "/reports",
  "/songs",
  "/users",
];

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior() {
    return { top: 0, left: 0 };
  },
});

router.onError((error) => {
  const message = String(error?.message || error || "");
  const isChunkLoadError = /Failed to fetch dynamically imported module|Importing a module script failed|Loading chunk .* failed/i.test(message);
  if (!isChunkLoadError || sessionStorage.getItem("route-chunk-reload") === "1") {
    return;
  }
  sessionStorage.setItem("route-chunk-reload", "1");
  window.location.reload();
});

router.afterEach(() => {
  sessionStorage.removeItem("route-chunk-reload");
});

router.beforeEach((to, _from, next) => {
  const { token, sessionTable } = readAuthState();
  const isAdminRoute = ADMIN_ROUTE_PREFIXES.some((prefix) => to.path === prefix || to.path.startsWith(`${prefix}/`));

  if (token && sessionTable === "users" && isAdminRoute) {
    next({ path: "/creator" });
    return;
  }

  if (to.path === "/creator") {
    if (isFrontGuestMode()) {
      clearAuthStorage();
      notifyAuthChanged();
      next({ path: "/login", query: { redirect: to.fullPath } });
      return;
    }
    if (!token || sessionTable !== "users") {
      next({ path: "/login", query: { redirect: to.fullPath } });
      return;
    }
    next();
    return;
  }

  if (!to.meta?.requiresAuth) {
    next();
    return;
  }

  if (token && sessionTable) {
    next();
    return;
  }

  next({ path: "/login", query: { redirect: to.fullPath } });
});

export default router;
