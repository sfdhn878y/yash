import { createRouter, createWebHistory } from "vue-router";

// Import pages
import Home from "../views/Home.vue";
import Login from "../views/Login.vue";
import Reg from "../views/Reg.vue";


const routes = [
  {
    path: "/",

    component: Home,
  },
  {
    path: "/Login",

    component: Login,
  },
   {
    path: "/reg",

    component: Reg,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
