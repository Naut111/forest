<template>
    <div :class="{'has-logo':showLogo}" :style="{ backgroundColor: settings.sideTheme === 'theme-dark' ? variables.menuBackground : variables.menuLightBackground }">
        <logo v-if="showLogo" :collapse="isCollapse" />
        <el-scrollbar :class="settings.sideTheme" wrap-class="scrollbar-wrapper">
            <el-menu
                :default-active="activeMenu"
                :collapse="isCollapse"
                :background-color="settings.sideTheme === 'theme-dark' ? variables.menuBackground : variables.menuLightBackground"
                :text-color="settings.sideTheme === 'theme-dark' ? variables.menuColor : variables.menuLightColor"
                :unique-opened="true"
                :active-text-color="settings.theme"
                :collapse-transition="false"
                mode="vertical"
            >
                <sidebar-item
                    v-for="(route, index) in filteredRouters"
                    :key="route.path  + index"
                    :item="route"
                    :base-path="route.path"
                />
            </el-menu>
        </el-scrollbar>
    </div>
</template>

<script>
import { mapGetters, mapState } from "vuex";
import Logo from "./Logo";
import SidebarItem from "./SidebarItem";
import variables from "@/assets/styles/variables.scss";

export default {
    components: { SidebarItem, Logo },
    computed: {
        ...mapState(["settings"]),
        ...mapGetters(["sidebarRouters", "sidebar"]),
        filteredRouters() {
            // 根据当前选择的企业行业类型过滤侧边栏菜单
            const viewAsId = sessionStorage.getItem('viewAsCompanyId')
            const viewAsIndustry = sessionStorage.getItem('viewAsIndustryType')

            // 平台视角或未选企业 → 显示所有菜单
            if (!viewAsId || viewAsId === '0' || !viewAsIndustry) {
                return this.sidebarRouters
            }

            // 行业→可见菜单路径映射
            const industryMenus = {
                agriculture: ['agriculture', 'iot', 'trace', 'emqx', 'index', '', 'credential', 'finance', 'system', 'monitor', 'tool'],
                forestry:    ['forestry',    'iot',          'emqx', 'index', '', 'credential', 'finance', 'system', 'monitor', 'tool'],
                livestock:   ['livestock',   'iot',          'emqx', 'index', '', 'credential', 'finance', 'system', 'monitor', 'tool'],
            }
            const allowedPaths = industryMenus[viewAsIndustry] || []
            if (allowedPaths.length === 0) return this.sidebarRouters

            return this.sidebarRouters.filter(route => {
                const p = (route.path || '').replace(/^\//, '')
                return allowedPaths.includes(p)
            })
        },
        activeMenu() {
            const route = this.$route;
            const { meta, path } = route;
            // if set path, the sidebar will highlight the path you set
            if (meta.activeMenu) {
                return meta.activeMenu;
            }
            return path;
        },
        showLogo() {
            return this.$store.state.settings.sidebarLogo;
        },
        variables() {
            return variables;
        },
        isCollapse() {
            return !this.sidebar.opened;
        }
    }
};
</script>
