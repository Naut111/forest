<template>
  <div class="app-container finance-dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="16" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-card-content">
            <div class="stat-icon" style="background-color: #e6f7ff;">
              <i class="el-icon-document" style="color: #1890ff; font-size: 28px;"></i>
            </div>
            <div class="stat-info">
              <div class="stat-label">总单据数</div>
              <div class="stat-value">{{ statistics.totalCount || 0 }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-card-content">
            <div class="stat-icon" style="background-color: #f6ffed;">
              <i class="el-icon-top" style="color: #52c41a; font-size: 28px;"></i>
            </div>
            <div class="stat-info">
              <div class="stat-label">总收入</div>
              <div class="stat-value" style="color: #52c41a;">{{ formatMoney(statistics.totalIncome) }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-card-content">
            <div class="stat-icon" style="background-color: #fff2f0;">
              <i class="el-icon-bottom" style="color: #f5222d; font-size: 28px;"></i>
            </div>
            <div class="stat-info">
              <div class="stat-label">总支出</div>
              <div class="stat-value" style="color: #f5222d;">{{ formatMoney(statistics.totalExpense) }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-card-content">
            <div class="stat-icon" style="background-color: #e6f7ff;">
              <i class="el-icon-data-analysis" style="color: #1890ff; font-size: 28px;"></i>
            </div>
            <div class="stat-info">
              <div class="stat-label">净额</div>
              <div class="stat-value" style="color: #1890ff;">{{ formatMoney(statistics.netAmount) }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <div slot="header" class="card-header">
            <span>按类型分布</span>
          </div>
          <div ref="pieChart" class="chart-container"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <div slot="header" class="card-header">
            <span>按月收支趋势</span>
          </div>
          <div ref="barChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最近单据 -->
    <el-card shadow="hover" class="recent-card">
      <div slot="header" class="card-header">
        <span>最近单据</span>
      </div>
      <el-table :data="recentDocuments" size="small" v-loading="loading">
        <el-table-column label="单据标题" align="center" prop="title" :show-overflow-tooltip="true" />
        <el-table-column label="单据号" align="center" prop="documentNo" width="160" :show-overflow-tooltip="true" />
        <el-table-column label="单据类型" align="center" prop="documentType" width="100">
          <template slot-scope="scope">
            <el-tag size="small">{{ formatDocumentType(scope.row.documentType) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="交易对方" align="center" prop="counterparty" :show-overflow-tooltip="true" />
        <el-table-column label="总金额" align="center" prop="totalAmount" width="120">
          <template slot-scope="scope">
            <span :style="{ color: scope.row.direction === '1' ? '#52c41a' : '#f5222d', fontWeight: 'bold' }">
              {{ formatMoney(scope.row.totalAmount) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="收支方向" align="center" prop="direction" width="90">
          <template slot-scope="scope">
            <el-tag :type="scope.row.direction === '1' ? 'success' : 'danger'" size="small">
              {{ scope.row.direction === '1' ? '收入' : '支出' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="付款状态" align="center" prop="paymentStatus" width="100">
          <template slot-scope="scope">
            <el-tag :type="paymentStatusTagType(scope.row.paymentStatus)" size="small">
              {{ formatPaymentStatus(scope.row.paymentStatus) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="单据日期" align="center" prop="documentDate" width="120">
          <template slot-scope="scope">
            <span>{{ parseTime(scope.row.documentDate, '{y}-{m}-{d}') }}</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { listDocument, getDocumentStatistics } from "@/api/finance/document";

export default {
  name: "FinanceDashboard",
  data() {
    return {
      loading: true,
      statistics: {
        totalCount: 0,
        totalIncome: 0,
        totalExpense: 0,
        netAmount: 0
      },
      recentDocuments: [],
      pieChart: null,
      barChart: null,
      // 单据类型选项
      documentTypeOptions: [
        { value: 'contract', label: '合同' },
        { value: 'invoice', label: '发票' },
        { value: 'receipt', label: '收据' },
        { value: 'bank_statement', label: '银行流水' },
        { value: 'payroll', label: '工资单' }
      ],
      // 付款状态选项
      paymentStatusOptions: [
        { value: '0', label: '未付' },
        { value: '1', label: '部分付款' },
        { value: '2', label: '已付' }
      ]
    };
  },
  created() {
    this.getStatistics();
    this.getRecentDocuments();
  },
  mounted() {
    this.$nextTick(() => {
      this.initPieChart();
      this.initBarChart();
    });
  },
  beforeDestroy() {
    if (this.pieChart) {
      this.pieChart.dispose();
      this.pieChart = null;
    }
    if (this.barChart) {
      this.barChart.dispose();
      this.barChart = null;
    }
  },
  methods: {
    /** 格式化金额 */
    formatMoney(value) {
      if (value === undefined || value === null) return '¥0.00';
      const num = Number(value);
      if (isNaN(num)) return '¥0.00';
      return '¥' + num.toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    },
    /** 格式化单据类型 */
    formatDocumentType(value) {
      const item = this.documentTypeOptions.find(opt => opt.value === value);
      return item ? item.label : value;
    },
    /** 格式化付款状态 */
    formatPaymentStatus(value) {
      const item = this.paymentStatusOptions.find(opt => opt.value === value);
      return item ? item.label : value;
    },
    /** 付款状态标签类型 */
    paymentStatusTagType(value) {
      const map = { '0': 'info', '1': 'warning', '2': 'success' };
      return map[value] || 'info';
    },
    /** 获取统计数据 */
    getStatistics() {
      getDocumentStatistics().then(response => {
        this.statistics = response.data || this.statistics;
        this.updatePieChart();
        this.updateBarChart();
      });
    },
    /** 获取最近单据 */
    getRecentDocuments() {
      this.loading = true;
      listDocument({ pageNum: 1, pageSize: 10 }).then(response => {
        this.recentDocuments = response.rows || [];
        this.loading = false;
      });
    },
    /** 初始化饼图 */
    initPieChart() {
      this.pieChart = this.$echarts.init(this.$refs.pieChart, 'macarons');
      this.pieChart.setOption({
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b} : {c} ({d}%)'
        },
        legend: {
          left: 'center',
          bottom: '10',
          data: this.documentTypeOptions.map(item => item.label)
        },
        series: [
          {
            name: '单据类型分布',
            type: 'pie',
            radius: ['40%', '70%'],
            center: ['50%', '45%'],
            data: [],
            animationEasing: 'cubicInOut',
            animationDuration: 1000
          }
        ]
      });
      window.addEventListener('resize', () => {
        if (this.pieChart) this.pieChart.resize();
      });
    },
    /** 初始化柱状图 */
    initBarChart() {
      this.barChart = this.$echarts.init(this.$refs.barChart, 'macarons');
      this.barChart.setOption({
        tooltip: {
          trigger: 'axis',
          axisPointer: { type: 'shadow' }
        },
        legend: {
          data: ['收入', '支出']
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          data: []
        },
        yAxis: {
          type: 'value',
          axisLabel: {
            formatter: function(value) {
              if (value >= 10000) return (value / 10000).toFixed(1) + '万';
              return value;
            }
          }
        },
        series: [
          {
            name: '收入',
            type: 'bar',
            itemStyle: { color: '#52c41a' },
            data: []
          },
          {
            name: '支出',
            type: 'bar',
            itemStyle: { color: '#f5222d' },
            data: []
          }
        ]
      });
      window.addEventListener('resize', () => {
        if (this.barChart) this.barChart.resize();
      });
    },
    /** 更新饼图数据 */
    updatePieChart() {
      if (!this.pieChart) return;
      const typeDistribution = this.statistics.typeDistribution || [];
      const pieData = typeDistribution.map(item => ({
        name: this.formatDocumentType(item.type),
        value: item.count
      }));
      // If no data from API, show placeholder
      if (pieData.length === 0) {
        this.documentTypeOptions.forEach(opt => {
          pieData.push({ name: opt.label, value: 0 });
        });
      }
      this.pieChart.setOption({
        series: [{
          data: pieData
        }]
      });
    },
    /** 更新柱状图数据 */
    updateBarChart() {
      if (!this.barChart) return;
      const monthlyTrend = this.statistics.monthlyTrend || [];
      const months = monthlyTrend.map(item => item.month);
      const incomeData = monthlyTrend.map(item => item.income || 0);
      const expenseData = monthlyTrend.map(item => item.expense || 0);
      // If no data from API, show recent 6 months placeholder
      if (months.length === 0) {
        const now = new Date();
        for (let i = 5; i >= 0; i--) {
          const d = new Date(now.getFullYear(), now.getMonth() - i, 1);
          months.push((d.getMonth() + 1) + '月');
          incomeData.push(0);
          expenseData.push(0);
        }
      }
      this.barChart.setOption({
        xAxis: { data: months },
        series: [
          { name: '收入', data: incomeData },
          { name: '支出', data: expenseData }
        ]
      });
    }
  }
};
</script>

<style scoped>
.finance-dashboard {
  padding: 16px;
}
.stat-cards {
  margin-bottom: 16px;
}
.stat-card .el-card__body {
  padding: 16px 20px;
}
.stat-card-content {
  display: flex;
  align-items: center;
}
.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 16px;
  flex-shrink: 0;
}
.stat-info {
  flex: 1;
}
.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 4px;
}
.stat-value {
  font-size: 22px;
  font-weight: bold;
  color: #303133;
}
.chart-row {
  margin-bottom: 16px;
}
.chart-container {
  width: 100%;
  height: 350px;
}
.card-header {
  font-size: 15px;
  font-weight: bold;
  color: #303133;
}
.recent-card {
  margin-bottom: 16px;
}
</style>
