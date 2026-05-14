<template>
  <el-dialog title="上传凭证" :visible.sync="dialogVisible" width="600px" append-to-body @close="handleClose">
    <el-form ref="form" :model="form" :rules="rules" label-width="100px">
      <el-form-item label="凭证类型" prop="credentialType">
        <el-select v-model="form.credentialType" placeholder="请选择凭证类型" @change="handleTypeChange">
          <el-option
            v-for="item in typeOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="凭证子类型" prop="credentialSubtype">
        <el-select v-model="form.credentialSubtype" placeholder="请选择凭证子类型">
          <el-option
            v-for="item in currentSubtypeOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="凭证标题" prop="title">
        <el-input v-model="form.title" placeholder="请输入凭证标题" />
      </el-form-item>
      <el-form-item label="对方单位" prop="counterparty">
        <el-input v-model="form.counterparty" placeholder="请输入对方单位" />
      </el-form-item>
      <el-form-item label="金额" prop="amount">
        <el-input-number v-model="form.amount" :precision="2" :min="0" controls-position="right" placeholder="请输入金额" />
      </el-form-item>
      <el-form-item label="文件上传" prop="fileUrl">
        <el-upload
          :action="uploadUrl"
          :headers="uploadHeaders"
          :on-success="handleUploadSuccess"
          :on-error="handleUploadError"
          :before-upload="handleBeforeUpload"
          :file-list="fileList"
          :limit="1"
          :on-exceed="handleExceed"
        >
          <el-button size="small" type="primary">选取文件</el-button>
          <div slot="tip" class="el-upload__tip">支持上传图片、PDF、Word等文件，大小不超过10MB</div>
        </el-upload>
      </el-form-item>
    </el-form>
    <div slot="footer" class="dialog-footer">
      <el-button type="primary" @click="submitForm" :loading="submitLoading">提 交</el-button>
      <el-button @click="handleClose">取 消</el-button>
    </div>
  </el-dialog>
</template>

<script>
import { addCredential } from "@/api/credential/credential";
import { getToken } from "@/utils/auth";

export default {
  name: "CredentialUpload",
  props: {
    visible: {
      type: Boolean,
      default: false
    },
    entityType: {
      type: String,
      default: ''
    },
    entityId: {
      type: [Number, String],
      default: undefined
    }
  },
  data() {
    return {
      // 提交加载
      submitLoading: false,
      // 文件列表
      fileList: [],
      // 上传地址
      uploadUrl: process.env.VUE_APP_BASE_API + '/common/upload',
      // 上传请求头
      uploadHeaders: {
        Authorization: "Bearer " + getToken()
      },
      // 凭证类型选项
      typeOptions: [
        { value: 'asset_origin', label: '资产来源' },
        { value: 'input_purchase', label: '投入品采购' },
        { value: 'production_record', label: '生产过程' },
        { value: 'labor_record', label: '人工管理' },
        { value: 'output_harvest', label: '产出/收获' },
        { value: 'logistics', label: '仓储物流' },
        { value: 'sales', label: '销售' }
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
      },
      // 表单参数
      form: {
        credentialType: undefined,
        credentialSubtype: undefined,
        title: undefined,
        counterparty: undefined,
        amount: undefined,
        fileUrl: undefined,
        entityType: undefined,
        entityId: undefined
      },
      // 表单校验
      rules: {
        credentialType: [
          { required: true, message: "凭证类型不能为空", trigger: "change" }
        ],
        title: [
          { required: true, message: "凭证标题不能为空", trigger: "blur" }
        ]
      }
    };
  },
  computed: {
    dialogVisible: {
      get() {
        return this.visible;
      },
      set(val) {
        this.$emit('update:visible', val);
      }
    },
    /** 当前凭证类型对应的子类型列表 */
    currentSubtypeOptions() {
      if (this.form.credentialType) {
        return this.subtypeMap[this.form.credentialType] || [];
      }
      return [];
    }
  },
  methods: {
    /** 凭证类型变更 */
    handleTypeChange() {
      this.form.credentialSubtype = undefined;
    },
    /** 上传前校验 */
    handleBeforeUpload(file) {
      const isLt10M = file.size / 1024 / 1024 < 10;
      if (!isLt10M) {
        this.$modal.msgError("上传文件大小不能超过 10MB!");
      }
      return isLt10M;
    },
    /** 上传成功回调 */
    handleUploadSuccess(response, file) {
      if (response.code === 200) {
        this.form.fileUrl = response.fileName;
        this.$modal.msgSuccess("上传成功");
      } else {
        this.$modal.msgError(response.msg || "上传失败");
      }
    },
    /** 上传失败回调 */
    handleUploadError() {
      this.$modal.msgError("上传文件失败");
    },
    /** 超出数量限制 */
    handleExceed() {
      this.$modal.msgWarning("最多只能上传1个文件");
    },
    /** 提交表单 */
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          this.submitLoading = true;
          const data = {
            ...this.form,
            entityType: this.entityType,
            entityId: this.entityId
          };
          addCredential(data).then(response => {
            this.$modal.msgSuccess("凭证上传成功");
            this.submitLoading = false;
            this.$emit('success');
            this.handleClose();
          }).catch(() => {
            this.submitLoading = false;
          });
        }
      });
    },
    /** 关闭对话框 */
    handleClose() {
      this.resetForm();
      this.$emit('update:visible', false);
      this.$emit('close');
    },
    /** 重置表单 */
    resetForm() {
      this.form = {
        credentialType: undefined,
        credentialSubtype: undefined,
        title: undefined,
        counterparty: undefined,
        amount: undefined,
        fileUrl: undefined,
        entityType: undefined,
        entityId: undefined
      };
      this.fileList = [];
      if (this.$refs["form"]) {
        this.$refs["form"].resetFields();
      }
    }
  }
};
</script>
