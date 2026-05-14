<template>
  <div class="app-container">
    <el-card>
      <div slot="header">
        <span>凭证链路</span>
        <el-button style="float:right" type="primary" size="small" @click="verifyAll">验证全链完整性</el-button>
      </div>

      <!-- Chain stage tabs -->
      <el-steps :active="activeStage" finish-status="success" align-center>
        <el-step v-for="stage in stages" :key="stage.value" :title="stage.label" :icon="stage.icon"></el-step>
      </el-steps>

      <!-- Timeline of credentials -->
      <el-timeline style="margin-top:30px">
        <el-timeline-item
          v-for="item in chainList"
          :key="item.credentialId"
          :timestamp="item.createTime"
          placement="top"
          :type="item.verificationStatus === '1' ? 'success' : item.verificationStatus === '2' ? 'danger' : 'warning'"
          :icon="item.verificationStatus === '1' ? 'el-icon-check' : 'el-icon-time'"
        >
          <el-card shadow="hover">
            <div style="display:flex;justify-content:space-between;align-items:center">
              <div>
                <strong>{{ item.title }}</strong>
                <el-tag size="mini" style="margin-left:8px">{{ getStageLabel(item.chainStage) }}</el-tag>
                <el-tag size="mini" type="info" style="margin-left:4px">{{ getSubtypeLabel(item.credentialType, item.credentialSubtype) }}</el-tag>
              </div>
              <div>
                <span v-if="item.amount" style="color:#E6A23C;font-weight:bold">&yen;{{ item.amount }}</span>
                <el-tag
                  :type="item.verificationStatus === '1' ? 'success' : item.verificationStatus === '2' ? 'danger' : 'warning'"
                  size="mini"
                  style="margin-left:8px"
                >
                  {{ item.verificationStatus === '1' ? '已验证' : item.verificationStatus === '2' ? '已拒绝' : '待验证' }}
                </el-tag>
              </div>
            </div>
            <div style="color:#909399;font-size:12px;margin-top:6px">
              {{ item.counterparty ? '对方: ' + item.counterparty : '' }}
              <span v-if="item.digitalHash" style="margin-left:12px">Hash: {{ item.digitalHash.substring(0,16) }}...</span>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>

      <el-empty v-if="chainList.length === 0" description="暂无凭证链路数据"></el-empty>
    </el-card>
  </div>
</template>

<script>
import { getCredentialChain, verifyCredential } from "@/api/credential/credential";

export default {
  name: "CredentialChain",
  data() {
    return {
      // 链路数据
      chainList: [],
      // 当前激活阶段
      activeStage: 0,
      // 阶段定义
      stages: [
        { value: 'asset_origin', label: '资产来源', icon: 'el-icon-document' },
        { value: 'input_purchase', label: '投入品采购', icon: 'el-icon-shopping-cart-full' },
        { value: 'production_record', label: '生产过程', icon: 'el-icon-setting' },
        { value: 'labor_record', label: '人工管理', icon: 'el-icon-user' },
        { value: 'output_harvest', label: '产出/收获', icon: 'el-icon-box' },
        { value: 'logistics', label: '仓储物流', icon: 'el-icon-truck' },
        { value: 'sales', label: '销售', icon: 'el-icon-money' }
      ],
      // 凭证子类型映射
      subtypeMap: {
        asset_origin: [
          { value: 'land_transfer', label: '土地流转合同' },
          { value: 'land_certificate', label: '土地证书' },
          { value: 'facility_permit', label: '设施许可' }
        ],
        input_purchase: [
          { value: 'seed_invoice', label: '种子发票' },
          { value: 'fertilizer_invoice', label: '肥料发票' },
          { value: 'pesticide_invoice', label: '农药发票' },
          { value: 'equipment_contract', label: '农机合同' }
        ],
        production_record: [
          { value: 'iot_data', label: '传感器数据' },
          { value: 'operation_log', label: '作业记录' },
          { value: 'inspection_report', label: '质检报告' }
        ],
        labor_record: [
          { value: 'employment_contract', label: '劳动合同' },
          { value: 'work_log', label: '工时记录' }
        ],
        output_harvest: [
          { value: 'harvest_record', label: '收获记录' },
          { value: 'quality_cert', label: '质量证书' }
        ],
        logistics: [
          { value: 'warehouse_receipt', label: '入库单' },
          { value: 'transport_record', label: '运输记录' }
        ],
        sales: [
          { value: 'sales_contract', label: '销售合同' },
          { value: 'sales_invoice', label: '销售发票' },
          { value: 'payment_record', label: '回款记录' }
        ]
      }
    };
  },
  created() {
    this.loadChain();
  },
  methods: {
    /** 加载凭证链路 */
    loadChain() {
      const projectId = this.$route.params.projectId || this.$route.query.projectId;
      if (projectId) {
        getCredentialChain(projectId).then(response => {
          this.chainList = response.data || [];
          this.calcActiveStage();
        });
      }
    },
    /** 计算当前激活的阶段 */
    calcActiveStage() {
      if (this.chainList.length === 0) {
        this.activeStage = 0;
        return;
      }
      const stageValues = this.stages.map(s => s.value);
      let maxIndex = 0;
      this.chainList.forEach(item => {
        const idx = stageValues.indexOf(item.chainStage);
        if (idx > maxIndex) {
          maxIndex = idx;
        }
      });
      this.activeStage = maxIndex;
    },
    /** 获取阶段标签 */
    getStageLabel(value) {
      const stage = this.stages.find(s => s.value === value);
      return stage ? stage.label : value;
    },
    /** 获取子类型标签 */
    getSubtypeLabel(type, subtype) {
      const list = this.subtypeMap[type] || [];
      const item = list.find(opt => opt.value === subtype);
      return item ? item.label : subtype;
    },
    /** 验证全链完整性 */
    verifyAll() {
      if (this.chainList.length === 0) {
        this.$modal.msgWarning("暂无凭证数据可验证");
        return;
      }
      const promises = this.chainList.map(item => verifyCredential(item.credentialId));
      Promise.all(promises).then(results => {
        const total = results.length;
        const passed = results.filter(r => r.data && r.data.valid).length;
        const failed = total - passed;
        if (failed === 0) {
          this.$msgbox({
            title: '全链验证结果',
            message: '全部 ' + total + ' 条凭证哈希链验证通过',
            type: 'success',
            confirmButtonText: '确定'
          });
        } else {
          this.$msgbox({
            title: '全链验证结果',
            message: '共 ' + total + ' 条凭证, ' + passed + ' 条验证通过, ' + failed + ' 条验证失败, 数据可能被篡改',
            type: 'error',
            confirmButtonText: '确定'
          });
        }
        this.loadChain();
      });
    }
  }
};
</script>
