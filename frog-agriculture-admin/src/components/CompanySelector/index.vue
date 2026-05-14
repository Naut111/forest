<template>
  <el-dropdown v-if="isPlatformAdmin" trigger="click" @command="handleCommand" class="company-selector-dropdown">
    <span class="company-selector">
      <i class="el-icon-office-building"></i>
      {{ currentCompanyName || '全部企业' }}
      <i class="el-icon-arrow-down"></i>
    </span>
    <el-dropdown-menu slot="dropdown">
      <el-dropdown-item command="0">全部企业（平台视角）</el-dropdown-item>
      <el-dropdown-item
        v-for="c in companies"
        :key="c.companyId"
        :command="String(c.companyId)"
      >
        {{ c.companyName }}
      </el-dropdown-item>
    </el-dropdown-menu>
  </el-dropdown>
</template>

<script>
import { mapGetters } from 'vuex'
import { listAllCompany } from '@/api/system/company'

export default {
  name: 'CompanySelector',
  data() {
    return {
      companies: [],
      currentCompanyName: ''
    }
  },
  computed: {
    ...mapGetters(['isPlatformAdmin'])
  },
  created() {
    if (this.isPlatformAdmin) {
      this.loadCompanies()
    }
  },
  methods: {
    loadCompanies() {
      listAllCompany().then(response => {
        this.companies = response.data || []
        // 从API数据恢复名称，不用sessionStorage缓存的旧值
        const savedId = sessionStorage.getItem('viewAsCompanyId')
        if (savedId && savedId !== '0') {
          const found = this.companies.find(c => String(c.companyId) === savedId)
          this.currentCompanyName = found ? found.companyName : ''
        }
      })
    },
    handleCommand(command) {
      const companyId = command
      if (companyId === '0') {
        sessionStorage.removeItem('viewAsCompanyId')
        sessionStorage.removeItem('viewAsCompanyName')
        sessionStorage.removeItem('viewAsIndustryType')
        this.currentCompanyName = ''
      } else {
        sessionStorage.setItem('viewAsCompanyId', companyId)
        const company = this.companies.find(c => String(c.companyId) === companyId)
        const name = company ? company.companyName : ''
        const industry = company ? company.industryType : ''
        sessionStorage.setItem('viewAsCompanyName', name)
        sessionStorage.setItem('viewAsIndustryType', industry)
        this.currentCompanyName = name
      }
      // 刷新当前页面数据
      this.$router.go(0)
    }
  }
}
</script>

<style lang="scss" scoped>
.company-selector-dropdown {
  display: inline-block;
  height: 100%;
  line-height: 50px;
  padding: 0 8px;
  vertical-align: text-bottom;
}

.company-selector {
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
