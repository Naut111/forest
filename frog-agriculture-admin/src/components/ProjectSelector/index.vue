<template>
  <el-dropdown trigger="click" @command="handleCommand" class="project-selector-dropdown">
    <span class="project-selector">
      <i class="el-icon-folder"></i>
      {{ displayLabel }}
      <i class="el-icon-arrow-down"></i>
    </span>
    <el-dropdown-menu slot="dropdown">
      <el-dropdown-item command="0">全部项目</el-dropdown-item>
      <el-dropdown-item
        v-for="p in projects"
        :key="p.projectId"
        :command="String(p.projectId)"
      >
        {{ p.projectName }}
      </el-dropdown-item>
    </el-dropdown-menu>
  </el-dropdown>
</template>

<script>
import { mapGetters } from 'vuex'
import { listAllProject, listAllByCompany } from '@/api/system/project'

export default {
  name: 'ProjectSelector',
  data() {
    return {
      projects: [],
      currentProjectName: ''
    }
  },
  computed: {
    ...mapGetters(['companyName']),
    displayLabel() {
      if (this.currentProjectName) {
        return this.companyName ? (this.companyName + ' | ' + this.currentProjectName) : this.currentProjectName
      }
      return '全部项目'
    }
  },
  created() {
    this.loadProjects()
    // 恢复上次选择
    const savedId = sessionStorage.getItem('currentProjectId')
    if (savedId && savedId !== '0') {
      this.currentProjectName = sessionStorage.getItem('currentProjectName') || ''
    }
  },
  methods: {
    loadProjects() {
      const viewAsCompanyId = sessionStorage.getItem('viewAsCompanyId')
      if (viewAsCompanyId && viewAsCompanyId !== '0') {
        listAllByCompany(viewAsCompanyId).then(response => {
          this.projects = response.data || []
        })
      } else {
        listAllProject().then(response => {
          this.projects = response.data || []
        })
      }
    },
    handleCommand(command) {
      const projectId = command
      if (projectId === '0') {
        sessionStorage.removeItem('currentProjectId')
        sessionStorage.removeItem('currentProjectName')
        this.currentProjectName = ''
        this.$store.commit('SET_CURRENT_PROJECT_ID', null)
      } else {
        sessionStorage.setItem('currentProjectId', projectId)
        const project = this.projects.find(p => String(p.projectId) === projectId)
        const name = project ? project.projectName : ''
        sessionStorage.setItem('currentProjectName', name)
        this.currentProjectName = name
        this.$store.commit('SET_CURRENT_PROJECT_ID', Number(projectId))
      }
    }
  }
}
</script>

<style lang="scss" scoped>
.project-selector-dropdown {
  display: inline-block;
  height: 100%;
  line-height: 50px;
  padding: 0 8px;
  vertical-align: text-bottom;
}

.project-selector {
  cursor: pointer;
  font-size: 14px;
  color: #5a5e66;

  i {
    margin: 0 2px;
  }

  &:hover {
    color: #409eff;
  }
}
</style>
