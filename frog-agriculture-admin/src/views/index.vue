<template>
  <div class="dashboard-container">
    <!-- ========== 平台管理员视图 ========== -->
    <div v-if="isPlatformAdmin" class="platform-dashboard">
      <!-- 顶部统计卡片 -->
      <el-row :gutter="16" class="stat-row">
        <el-col :span="6">
          <div class="stat-card" style="border-left: 4px solid #409EFF">
            <div class="stat-icon" style="background:#409EFF"><i class="el-icon-office-building"></i></div>
            <div class="stat-info">
              <div class="stat-value">{{ overview.totalCompanies || 0 }}</div>
              <div class="stat-label">入驻企业</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card" style="border-left: 4px solid #67C23A">
            <div class="stat-icon" style="background:#67C23A"><i class="el-icon-folder-opened"></i></div>
            <div class="stat-info">
              <div class="stat-value">{{ overview.totalProjects || 0 }}</div>
              <div class="stat-label">运行项目</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card" style="border-left: 4px solid #E6A23C">
            <div class="stat-icon" style="background:#E6A23C"><i class="el-icon-s-data"></i></div>
            <div class="stat-info">
              <div class="stat-value">{{ deviceTotal || 0 }}</div>
              <div class="stat-label">接入设备</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card" style="border-left: 4px solid #F56C6C">
            <div class="stat-icon" style="background:#F56C6C"><i class="el-icon-document-checked"></i></div>
            <div class="stat-info">
              <div class="stat-value">{{ credentialCount || 0 }}</div>
              <div class="stat-label">凭证总数</div>
            </div>
          </div>
        </el-col>
      </el-row>

      <el-row :gutter="16" style="margin-top:16px">
        <!-- 行业分布 -->
        <el-col :span="8">
          <el-card shadow="hover">
            <div slot="header"><span style="font-weight:600">行业分布</span></div>
            <div ref="industryChart" style="height:280px"></div>
          </el-card>
        </el-col>

        <!-- 企业列表 -->
        <el-col :span="16">
          <el-card shadow="hover">
            <div slot="header">
              <span style="font-weight:600">企业概览</span>
              <el-button style="float:right" type="text" icon="el-icon-plus" @click="$router.push('/system/company')">管理企业</el-button>
            </div>
            <el-table :data="overview.companyList || []" size="small" style="width:100%" :max-height="280">
              <el-table-column prop="companyName" label="企业名称" min-width="160" show-overflow-tooltip />
              <el-table-column prop="industryType" label="行业" width="80" align="center">
                <template slot-scope="scope">
                  <el-tag size="mini" :type="industryTagType(scope.row.industryType)">{{ industryLabel(scope.row.industryType) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="projectCount" label="项目数" width="70" align="center" />
              <el-table-column prop="contactPerson" label="联系人" width="80" />
              <el-table-column prop="companyStatus" label="状态" width="70" align="center">
                <template slot-scope="scope">
                  <el-tag size="mini" :type="scope.row.companyStatus === '0' ? 'success' : 'danger'">{{ scope.row.companyStatus === '0' ? '正常' : '停用' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="80" align="center">
                <template slot-scope="scope">
                  <el-button type="text" size="mini" @click="viewCompany(scope.row)">查看</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>

      <!-- 项目列表 -->
      <el-row :gutter="16" style="margin-top:16px">
        <el-col :span="24">
          <el-card shadow="hover">
            <div slot="header">
              <span style="font-weight:600">项目动态</span>
              <el-button style="float:right" type="text" icon="el-icon-plus" @click="$router.push('/system/project')">管理项目</el-button>
            </div>
            <el-table :data="overview.projectList || []" size="small" :max-height="240">
              <el-table-column prop="projectName" label="项目名称" min-width="180" show-overflow-tooltip />
              <el-table-column prop="industryType" label="行业" width="80" align="center">
                <template slot-scope="scope">
                  <el-tag size="mini" :type="industryTagType(scope.row.industryType)">{{ industryLabel(scope.row.industryType) }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="projectLocation" label="所在地" width="150" show-overflow-tooltip />
              <el-table-column prop="projectArea" label="面积" width="100" align="right">
                <template slot-scope="scope">{{ scope.row.projectArea ? scope.row.projectArea + ' 亩' : '-' }}</template>
              </el-table-column>
              <el-table-column prop="startDate" label="开始日期" width="110" />
              <el-table-column prop="status" label="状态" width="70" align="center">
                <template slot-scope="scope">
                  <el-tag size="mini" :type="scope.row.status === '0' ? 'success' : 'info'">{{ scope.row.status === '0' ? '进行中' : '已结束' }}</el-tag>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-col>
      </el-row>
    </div>

    <!-- ========== 企业用户视图（保留原有） ========== -->
    <div v-else class="enterprise-dashboard">
      <div class="index">
        <el-row :gutter="10">
          <el-col :span="8">
            <data-panel title="基地概况">
              <div class="main flex fdc">
                <el-row :gutter="10" class="flex1">
                  <el-col :span="8" class="h100 flex aic"><data-box icon="el-icon-s-data" backgroundColor="#5470c6" text="基地面积(亩)" :value="baseInfo.areaCount" class="flex1"></data-box></el-col>
                  <el-col :span="8" class="h100 flex aic"><data-box icon="el-icon-s-finance" backgroundColor="#91cc75" text="种养种类(种)" :value="baseInfo.germplasmCount" class="flex1"></data-box></el-col>
                  <el-col :span="8" class="h100 flex aic"><data-box icon="el-icon-s-grid" backgroundColor="#fac858" text="地块数量(块)" :value="baseInfo.diCount" class="flex1"></data-box></el-col>
                </el-row>
                <el-row :gutter="10" class="margin-top-10 flex1">
                  <el-col :span="8" class="h100 flex aic"><data-box icon="el-icon-s-custom" backgroundColor="#ee6666" text="人员总数(位)" :value="baseInfo.employeeCount" class="flex1"></data-box></el-col>
                  <el-col :span="8" class="h100 flex aic"><data-box icon="el-icon-s-claim" backgroundColor="#73c0de" text="种植批次(批)" :value="baseInfo.batchCount" class="flex1"></data-box></el-col>
                  <el-col :span="8" class="h100 flex aic"><data-box icon="el-icon-s-shop" backgroundColor="#3ba272" text="大棚数量(个)" :value="baseInfo.pengCount" class="flex1"></data-box></el-col>
                </el-row>
              </div>
            </data-panel>
          </el-col>
          <el-col :span="8">
            <data-panel title="设备统计" more="更多设备" link="/iot/device">
              <div class="main">
                <el-row class="h100" :gutter="10">
                  <el-col :md="10" class="h100"><div ref="indexDeviceCountChart" class="h100"></div></el-col>
                  <el-col :md="7" class="h100 flex fdc jcsa">
                    <data-box v-for="item in deviceCountList.slice(0,2)" :key="item.name+'a'" :text="item.name+'(台)'" :value="item.value" :isBorder="false" :isIcon="false"></data-box>
                  </el-col>
                  <el-col :md="7" class="h100 flex fdc jcsa">
                    <data-box v-for="item in deviceCountList.slice(2,4)" :key="item.name+'b'" :text="item.name+'(台)'" :value="item.value" :isBorder="false" :isIcon="false"></data-box>
                  </el-col>
                </el-row>
              </div>
            </data-panel>
          </el-col>
          <el-col :span="8">
            <data-panel title="农事统计">
              <div class="main">
                <el-row class="h100" :gutter="10">
                  <el-col :md="10" class="h100"><div ref="indexServiceMonitorChart" class="h100"></div></el-col>
                  <el-col :md="14" class="h100 flex fdc jcsa">
                    <data-box v-for="item in taskInfo" :key="item.name" :text="item.name+'(条)'" :value="item.value" :isBorder="false" :isIcon="false"></data-box>
                  </el-col>
                </el-row>
              </div>
            </data-panel>
          </el-col>
        </el-row>
        <el-row :gutter="10" class="margin-top-10">
          <el-col :span="24">
            <data-panel title="地图总览">
              <div class="mapMain">
                <div id="indexMap"></div>
              </div>
            </data-panel>
          </el-col>
        </el-row>
      </div>
    </div>
  </div>
</template>

<script>
import { mapGetters } from 'vuex'
import { selectBaseInfo, selectDeviceInfo, selectTaskInfo } from "@/api/agriculture/dataStatistics"
import DataPanel from "./components/DataPanel"
import DataBox from "./components/DataBox"
import { pieChart } from "./components/DataChart"
import { listLand } from "@/api/agriculture/land"
import { listDevice } from "@/api/iot/device"
import { getBaseinfoLimitOne } from "@/api/agriculture/baseinfo"
import { initViewer, addPolygon, addMarker, fitView, destroy } from '@/utils/cesiumMap'
import request from '@/utils/request'

export default {
  name: "Index",
  components: { DataPanel, DataBox },
  computed: {
    ...mapGetters(['isPlatformAdmin'])
  },
  data() {
    return {
      // 平台数据
      overview: {},
      deviceTotal: 0,
      credentialCount: 0,
      // 企业数据
      landList: [],
      deviceList: [],
      baseUrl: process.env.VUE_APP_BASE_API,
      baseInfo: { areaCount: 0, germplasmCount: 0, diCount: 0, employeeCount: 0, batchCount: 0, pengCount: 0 },
      deviceCountList: [],
      taskInfo: [],
      viewer: null,
    }
  },
  async mounted() {
    if (this.isPlatformAdmin) {
      await this.loadPlatformData()
    } else {
      await this.loadEnterpriseData()
    }
  },
  methods: {
    // ========== 平台管理员 ==========
    async loadPlatformData() {
      try {
        const res = await request({ url: '/system/dashboard/overview', method: 'get' })
        this.overview = res.data || {}

        // 设备总数
        try {
          const devRes = await listDevice()
          this.deviceTotal = devRes.total || 0
        } catch(e) { this.deviceTotal = 0 }

        // 凭证总数
        try {
          const credRes = await request({ url: '/credential/list', method: 'get', params: { pageSize: 1 } })
          this.credentialCount = credRes.total || 0
        } catch(e) { this.credentialCount = 0 }

        // 行业分布饼图
        this.$nextTick(() => {
          if (this.$refs.industryChart && this.overview.industryCount) {
            const labels = this.overview.industryLabels || {}
            const data = Object.entries(this.overview.industryCount).map(([k, v]) => ({
              name: labels[k] || k,
              value: v
            }))
            const chart = this.$echarts.init(this.$refs.industryChart)
            chart.setOption({
              tooltip: { trigger: 'item' },
              color: ['#67C23A', '#409EFF', '#E6A23C', '#F56C6C'],
              series: [{
                type: 'pie',
                radius: ['40%', '70%'],
                avoidLabelOverlap: false,
                itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
                label: { show: true, formatter: '{b}\n{c}家' },
                data: data
              }]
            })
          }
        })
      } catch(e) {
        console.error('加载平台数据失败', e)
      }
    },

    // ========== 企业用户 ==========
    async loadEnterpriseData() {
      try { await this.getBaseInfo() } catch(e) {}
      this.initMap()
      try { await this.getDate() } catch(e) {}
      this.$nextTick(() => {
        if (this.$refs.indexDeviceCountChart && this.deviceCountList.length) {
          pieChart(this.$refs.indexDeviceCountChart, '设备数量', '设备总数(个)', this.deviceCountList, this.deviceTotal)
        }
        if (this.$refs.indexServiceMonitorChart && this.taskInfo.length) {
          pieChart(this.$refs.indexServiceMonitorChart, '农事任务', '任务进度(%)', this.taskInfo, this.$taskTotal)
        }
      })
      try {
        await this.getDeviceList()
        await this.getLandList()
        this.addFeatures()
      } catch(e) {}
    },
    initMap() {
      this.$nextTick(() => {
        const el = document.getElementById('indexMap')
        if (el) { this.viewer = initViewer("indexMap") }
      })
    },
    async getBaseInfo() {
      const { data } = await getBaseinfoLimitOne()
      if (data && data.baseCoordinate) {
        this.$zb = data.baseCoordinate.split(',')
      }
    },
    async getLandList() {
      const { rows } = await listLand()
      this.landList = rows || []
    },
    async getDeviceList() {
      const { rows } = await listDevice()
      this.deviceList = rows || []
    },
    addFeatures() {
      if (!this.viewer) return
      this.landList.forEach(item => {
        if (item.landPath) {
          addPolygon(this.viewer, item.landPath.replace(/\|/g, ';'),
            { fillColor: item.fillColor, fillOpacity: item.fillOpacity, strokeColor: item.strokeColor, strokeOpacity: item.strokeOpacity },
            { name: item.landName, id: item.landId })
        }
      })
      this.deviceList.forEach(device => {
        if (device.longitude && device.latitude) {
          let imgUrl = device.imgUrl ? (device.imgUrl.split(',').length > 1 ? device.imgUrl.split(',')[1] : device.imgUrl) : ''
          addMarker(this.viewer, Number(device.longitude), Number(device.latitude), {
            name: device.deviceName, icon: imgUrl ? this.baseUrl + imgUrl : undefined, id: device.deviceId, width: 26, height: 26
          })
        }
      })
      fitView(this.viewer)
    },
    async getDate() {
      try {
        const res = await selectBaseInfo()
        if (res.rows && res.rows[0]) this.baseInfo = res.rows[0]
      } catch(e) {}
      try {
        const res2 = await selectDeviceInfo()
        if (res2.rows && res2.rows.length > 4) {
          this.deviceCountList = res2.rows.slice(0, 4).map(item => ({ name: item.productName, value: item.deviceCount }))
          this.deviceTotal = res2.rows[4].deviceCount
        }
      } catch(e) {}
      try {
        const res5 = await selectTaskInfo()
        let wfp = 0, yfp = 0, jxz = 0, ywc = 0
        if (res5.rows) {
          res5.rows.forEach(item => {
            if (item.status == 0) wfp = item.num
            if (item.status == 1) yfp = item.num
            if (item.status == 2) jxz = item.num
            if (item.status == 3) ywc = item.num
          })
        }
        this.$taskTotal = (wfp + yfp + ywc + jxz) == 0 ? 0 : (ywc * 100 / (wfp + yfp + ywc + jxz)).toFixed(2)
        this.taskInfo = [{ name: '未分配', value: wfp }, { name: '已分配', value: yfp }, { name: '进行中', value: jxz }, { name: '已完成', value: ywc }]
      } catch(e) {}
    },

    // 辅助
    industryLabel(type) {
      const map = { agriculture: '农业', forestry: '林业', livestock: '畜牧业' }
      return map[type] || type || '-'
    },
    industryTagType(type) {
      const map = { agriculture: 'success', forestry: '', livestock: 'warning' }
      return map[type] || 'info'
    },
    viewCompany(row) {
      // 切换到该企业视角
      sessionStorage.setItem('viewAsCompanyId', row.companyId)
      this.$router.push('/system/company')
    }
  },
  beforeDestroy() {
    if (this.viewer) {
      destroy(this.viewer)
      this.viewer = null
    }
  }
}
</script>

<style lang="scss" scoped>
.dashboard-container {
  padding: 16px;
  background: #f0f2f5;
  min-height: calc(100vh - 84px);
}

// 平台管理员展板
.platform-dashboard {
  .stat-row {
    .stat-card {
      background: #fff;
      border-radius: 8px;
      padding: 20px 24px;
      display: flex;
      align-items: center;
      gap: 16px;
      box-shadow: 0 1px 4px rgba(0,0,0,0.06);
      transition: box-shadow 0.3s;
      &:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.1); }

      .stat-icon {
        width: 52px;
        height: 52px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        font-size: 24px;
        flex-shrink: 0;
      }

      .stat-info {
        .stat-value {
          font-size: 28px;
          font-weight: 700;
          color: #303133;
          line-height: 1.2;
        }
        .stat-label {
          font-size: 13px;
          color: #909399;
          margin-top: 4px;
        }
      }
    }
  }
}

// 企业用户视图
.enterprise-dashboard {
  $margin: 10px;
  .index {
    // height: calc(100vh - 84px - #{$margin} * 2);
  }
  .main {
    box-sizing: border-box;
    height: 220px;
    padding: 10px;
  }
  .mapMain {
    box-sizing: border-box;
    height: 400px;
    padding: 5px;
    #indexMap {
      width: 100%;
      height: 100%;
    }
  }
}
</style>
