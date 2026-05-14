<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" :inline="true" v-show="showSearch" label-width="68px">
      <el-form-item label="凭证类型" prop="credentialType">
        <el-select v-model="queryParams.credentialType" placeholder="凭证类型" clearable size="small">
          <el-option
            v-for="item in typeOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="验证状态" prop="verificationStatus">
        <el-select v-model="queryParams.verificationStatus" placeholder="验证状态" clearable size="small">
          <el-option
            v-for="item in statusOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="日期范围">
        <el-date-picker
          v-model="dateRange"
          size="small"
          style="width: 240px"
          value-format="yyyy-MM-dd"
          type="daterange"
          range-separator="-"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
        ></el-date-picker>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="el-icon-search" size="mini" @click="handleQuery">搜索</el-button>
        <el-button icon="el-icon-refresh" size="mini" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button
          type="primary"
          plain
          icon="el-icon-plus"
          size="mini"
          @click="handleAdd"
          v-hasPermi="['credential:credential:add']"
        >新增</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="success"
          plain
          icon="el-icon-edit"
          size="mini"
          :disabled="single"
          @click="handleUpdate"
          v-hasPermi="['credential:credential:edit']"
        >修改</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="danger"
          plain
          icon="el-icon-delete"
          size="mini"
          :disabled="multiple"
          @click="handleDelete"
          v-hasPermi="['credential:credential:remove']"
        >删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="warning"
          plain
          icon="el-icon-download"
          size="mini"
          @click="handleExport"
          v-hasPermi="['credential:credential:export']"
        >导出</el-button>
      </el-col>
      <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="credentialList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
      <el-table-column label="凭证标题" align="center" prop="title" :show-overflow-tooltip="true" />
      <el-table-column label="凭证类型" align="center" prop="credentialType">
        <template slot-scope="scope">
          <el-tag :type="typeTagMap[scope.row.credentialType] || 'info'" size="small">
            {{ formatType(scope.row.credentialType) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="凭证子类型" align="center" prop="credentialSubtype">
        <template slot-scope="scope">
          <span>{{ formatSubtype(scope.row.credentialType, scope.row.credentialSubtype) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="对方单位" align="center" prop="counterparty" :show-overflow-tooltip="true" />
      <el-table-column label="金额" align="center" prop="amount">
        <template slot-scope="scope">
          <span v-if="scope.row.amount" style="color:#E6A23C;font-weight:bold">{{ scope.row.amount }}</span>
        </template>
      </el-table-column>
      <el-table-column label="验证状态" align="center" prop="verificationStatus">
        <template slot-scope="scope">
          <el-tag
            :type="scope.row.verificationStatus === '1' ? 'success' : scope.row.verificationStatus === '2' ? 'danger' : 'warning'"
            size="small"
          >{{ formatStatus(scope.row.verificationStatus) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="凭证日期" align="center" prop="credentialDate" width="120">
        <template slot-scope="scope">
          <span>{{ parseTime(scope.row.credentialDate, '{y}-{m}-{d}') }}</span>
        </template>
      </el-table-column>
      <el-table-column label="创建时间" align="center" prop="createTime" width="180">
        <template slot-scope="scope">
          <span>{{ parseTime(scope.row.createTime) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="240">
        <template slot-scope="scope">
          <el-button
            size="mini"
            type="text"
            icon="el-icon-view"
            @click="handleView(scope.row)"
            v-hasPermi="['credential:credential:query']"
          >查看</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-circle-check"
            @click="handleVerify(scope.row)"
            v-hasPermi="['credential:credential:verify']"
          >验证</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['credential:credential:edit']"
          >编辑</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['credential:credential:remove']"
          >删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <pagination
      v-show="total>0"
      :total="total"
      :page.sync="queryParams.pageNum"
      :limit.sync="queryParams.pageSize"
      @pagination="getList"
    />

    <!-- 添加或修改凭证对话框 -->
    <el-dialog :title="title" :visible.sync="open" width="600px" append-to-body>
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
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="对方单位" prop="counterparty">
          <el-input v-model="form.counterparty" placeholder="请输入对方单位" />
        </el-form-item>
        <el-form-item label="金额" prop="amount">
          <el-input-number v-model="form.amount" :precision="2" :min="0" controls-position="right" placeholder="请输入金额" />
        </el-form-item>
        <el-form-item label="凭证日期" prop="credentialDate">
          <el-date-picker
            v-model="form.credentialDate"
            type="date"
            value-format="yyyy-MM-dd"
            placeholder="选择凭证日期"
          ></el-date-picker>
        </el-form-item>
        <el-form-item label="关联实体类型" prop="entityType" v-if="form.entityType">
          <el-select v-model="form.entityType" placeholder="关联实体类型">
            <el-option label="农业用地" value="agriculture_land" />
            <el-option label="种植批次" value="agriculture_crop_batch" />
            <el-option label="生产记录" value="agriculture_record" />
            <el-option label="销售记录" value="agriculture_sell" />
          </el-select>
        </el-form-item>
        <el-form-item label="关联实体ID" prop="entityId" v-if="form.entityId">
          <el-input v-model="form.entityId" placeholder="关联实体ID" />
        </el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="submitForm">确 定</el-button>
        <el-button @click="cancel">取 消</el-button>
      </div>
    </el-dialog>

    <!-- 查看凭证详情对话框 -->
    <el-dialog title="凭证详情" :visible.sync="viewOpen" width="600px" append-to-body>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="凭证标题">{{ viewForm.title }}</el-descriptions-item>
        <el-descriptions-item label="凭证类型">{{ formatType(viewForm.credentialType) }}</el-descriptions-item>
        <el-descriptions-item label="凭证子类型">{{ formatSubtype(viewForm.credentialType, viewForm.credentialSubtype) }}</el-descriptions-item>
        <el-descriptions-item label="对方单位">{{ viewForm.counterparty }}</el-descriptions-item>
        <el-descriptions-item label="金额">{{ viewForm.amount }}</el-descriptions-item>
        <el-descriptions-item label="验证状态">{{ formatStatus(viewForm.verificationStatus) }}</el-descriptions-item>
        <el-descriptions-item label="凭证日期">{{ viewForm.credentialDate }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ viewForm.createTime }}</el-descriptions-item>
        <el-descriptions-item label="描述" :span="2">{{ viewForm.description }}</el-descriptions-item>
        <el-descriptions-item label="数字哈希" :span="2">{{ viewForm.digitalHash }}</el-descriptions-item>
      </el-descriptions>
      <div slot="footer" class="dialog-footer">
        <el-button @click="viewOpen = false">关 闭</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listCredential, getCredential, delCredential, addCredential, updateCredential, verifyCredential } from "@/api/credential/credential";

export default {
  name: "Credential",
  data() {
    return {
      // 遮罩层
      loading: true,
      // 选中数组
      ids: [],
      // 非单个禁用
      single: true,
      // 非多个禁用
      multiple: true,
      // 显示搜索条件
      showSearch: true,
      // 总条数
      total: 0,
      // 凭证表格数据
      credentialList: [],
      // 弹出层标题
      title: "",
      // 是否显示弹出层
      open: false,
      // 查看详情弹出层
      viewOpen: false,
      // 查看详情数据
      viewForm: {},
      // 日期范围
      dateRange: [],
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
      // 凭证类型Tag颜色映射
      typeTagMap: {
        'asset_origin': '',
        'input_purchase': 'success',
        'production_record': 'warning',
        'labor_record': 'info',
        'output_harvest': 'success',
        'logistics': 'warning',
        'sales': 'danger'
      },
      // 验证状态选项
      statusOptions: [
        { value: '0', label: '待验证' },
        { value: '1', label: '已验证' },
        { value: '2', label: '已拒绝' }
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
      // 查询参数
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        credentialType: undefined,
        verificationStatus: undefined
      },
      // 表单参数
      form: {},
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
    /** 当前凭证类型对应的子类型列表 */
    currentSubtypeOptions() {
      if (this.form.credentialType) {
        return this.subtypeMap[this.form.credentialType] || [];
      }
      return [];
    }
  },
  created() {
    this.getList();
  },
  methods: {
    /** 查询凭证列表 */
    getList() {
      this.loading = true;
      listCredential(this.addDateRange(this.queryParams, this.dateRange)).then(response => {
        this.credentialList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    /** 格式化凭证类型 */
    formatType(value) {
      const item = this.typeOptions.find(opt => opt.value === value);
      return item ? item.label : value;
    },
    /** 格式化凭证子类型 */
    formatSubtype(type, subtype) {
      const list = this.subtypeMap[type] || [];
      const item = list.find(opt => opt.value === subtype);
      return item ? item.label : subtype;
    },
    /** 格式化验证状态 */
    formatStatus(value) {
      const item = this.statusOptions.find(opt => opt.value === value);
      return item ? item.label : value;
    },
    /** 凭证类型变更 */
    handleTypeChange() {
      this.form.credentialSubtype = undefined;
    },
    // 取消按钮
    cancel() {
      this.open = false;
      this.reset();
    },
    // 表单重置
    reset() {
      this.form = {
        credentialId: undefined,
        credentialType: undefined,
        credentialSubtype: undefined,
        title: undefined,
        description: undefined,
        counterparty: undefined,
        amount: undefined,
        credentialDate: undefined,
        entityType: undefined,
        entityId: undefined
      };
      this.resetForm("form");
    },
    /** 搜索按钮操作 */
    handleQuery() {
      this.queryParams.pageNum = 1;
      this.getList();
    },
    /** 重置按钮操作 */
    resetQuery() {
      this.dateRange = [];
      this.resetForm("queryForm");
      this.handleQuery();
    },
    // 多选框选中数据
    handleSelectionChange(selection) {
      this.ids = selection.map(item => item.credentialId);
      this.single = selection.length != 1;
      this.multiple = !selection.length;
    },
    /** 新增按钮操作 */
    handleAdd() {
      this.reset();
      this.open = true;
      this.title = "添加凭证";
    },
    /** 查看按钮操作 */
    handleView(row) {
      getCredential(row.credentialId).then(response => {
        this.viewForm = response.data;
        this.viewOpen = true;
      });
    },
    /** 验证按钮操作 */
    handleVerify(row) {
      verifyCredential(row.credentialId).then(response => {
        if (response.data && response.data.valid) {
          this.$msgbox({
            title: '验证结果',
            message: '哈希链验证通过',
            type: 'success',
            confirmButtonText: '确定'
          });
        } else {
          this.$msgbox({
            title: '验证结果',
            message: '哈希链验证失败, 数据可能被篡改',
            type: 'error',
            confirmButtonText: '确定'
          });
        }
        this.getList();
      });
    },
    /** 修改按钮操作 */
    handleUpdate(row) {
      this.reset();
      const credentialId = row.credentialId || this.ids;
      getCredential(credentialId).then(response => {
        this.form = response.data;
        this.open = true;
        this.title = "修改凭证";
      });
    },
    /** 提交按钮 */
    submitForm: function() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.credentialId != undefined) {
            updateCredential(this.form).then(response => {
              this.$modal.msgSuccess("修改成功");
              this.open = false;
              this.getList();
            });
          } else {
            addCredential(this.form).then(response => {
              this.$modal.msgSuccess("新增成功");
              this.open = false;
              this.getList();
            });
          }
        }
      });
    },
    /** 删除按钮操作 */
    handleDelete(row) {
      const credentialIds = row.credentialId || this.ids;
      this.$modal.confirm('是否确认删除凭证编号为"' + credentialIds + '"的数据项？').then(function() {
        return delCredential(credentialIds);
      }).then(() => {
        this.getList();
        this.$modal.msgSuccess("删除成功");
      }).catch(() => {});
    },
    /** 导出按钮操作 */
    handleExport() {
      this.download('credential/export', {
        ...this.queryParams
      }, `credential_${new Date().getTime()}.xlsx`);
    }
  }
};
</script>
