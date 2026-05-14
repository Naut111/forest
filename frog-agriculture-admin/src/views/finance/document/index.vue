<template>
  <div class="app-container">
    <!-- 统计卡片 -->
    <el-row :gutter="16" class="stat-cards mb8">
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

    <!-- 搜索表单 -->
    <el-form :model="queryParams" ref="queryForm" :inline="true" v-show="showSearch" label-width="68px">
      <el-form-item label="单据类型" prop="documentType">
        <el-select v-model="queryParams.documentType" placeholder="单据类型" clearable size="small">
          <el-option
            v-for="item in documentTypeOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="收支方向" prop="direction">
        <el-select v-model="queryParams.direction" placeholder="收支方向" clearable size="small">
          <el-option
            v-for="item in directionOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="付款状态" prop="paymentStatus">
        <el-select v-model="queryParams.paymentStatus" placeholder="付款状态" clearable size="small">
          <el-option
            v-for="item in paymentStatusOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="交易对方" prop="counterparty">
        <el-input
          v-model="queryParams.counterparty"
          placeholder="请输入交易对方"
          clearable
          size="small"
          @keyup.enter.native="handleQuery"
        />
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

    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button
          type="primary"
          plain
          icon="el-icon-plus"
          size="mini"
          @click="handleAdd"
          v-hasPermi="['finance:document:add']"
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
          v-hasPermi="['finance:document:edit']"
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
          v-hasPermi="['finance:document:remove']"
        >删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="warning"
          plain
          icon="el-icon-download"
          size="mini"
          @click="handleExport"
          v-hasPermi="['finance:document:export']"
        >导出</el-button>
      </el-col>
      <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="documentList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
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
      <el-table-column label="来源" align="center" prop="source" width="80">
        <template slot-scope="scope">
          <el-tag type="info" size="small">{{ formatSource(scope.row.source) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="单据日期" align="center" prop="documentDate" width="120">
        <template slot-scope="scope">
          <span>{{ parseTime(scope.row.documentDate, '{y}-{m}-{d}') }}</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="200">
        <template slot-scope="scope">
          <el-button
            size="mini"
            type="text"
            icon="el-icon-view"
            @click="handleView(scope.row)"
            v-hasPermi="['finance:document:query']"
          >详情</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['finance:document:edit']"
          >修改</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['finance:document:remove']"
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

    <!-- 添加或修改单据对话框 -->
    <el-dialog :title="title" :visible.sync="open" width="900px" append-to-body :close-on-click-modal="false">
      <el-form ref="form" :model="form" :rules="rules" label-width="100px">
        <div class="section-title">基本信息</div>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="单据类型" prop="documentType">
              <el-select v-model="form.documentType" placeholder="请选择单据类型" style="width: 100%;">
                <el-option
                  v-for="item in documentTypeOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="收支方向" prop="direction">
              <el-radio-group v-model="form.direction">
                <el-radio label="0">支出</el-radio>
                <el-radio label="1">收入</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="单据标题" prop="title">
              <el-input v-model="form.title" placeholder="请输入单据标题" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="单据号" prop="documentNo">
              <el-input v-model="form.documentNo" placeholder="请输入单据号" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="交易对方" prop="counterparty">
              <el-input v-model="form.counterparty" placeholder="请输入交易对方" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="币种" prop="currency">
              <el-select v-model="form.currency" placeholder="请选择币种" style="width: 100%;">
                <el-option label="CNY" value="CNY" />
                <el-option label="USD" value="USD" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="单据日期" prop="documentDate">
              <el-date-picker
                v-model="form.documentDate"
                type="date"
                value-format="yyyy-MM-dd"
                placeholder="请选择单据日期"
                style="width: 100%;"
              ></el-date-picker>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="付款状态" prop="paymentStatus">
              <el-select v-model="form.paymentStatus" placeholder="请选择付款状态" style="width: 100%;">
                <el-option
                  v-for="item in paymentStatusOptions"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="24">
            <el-form-item label="附件">
              <file-upload v-model="form.attachment" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="24">
            <el-form-item label="备注" prop="remark">
              <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注" />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- 明细项 -->
        <div class="section-title">明细项</div>
        <el-table :data="form.items" border size="small" class="items-table">
          <el-table-column label="品名" min-width="120">
            <template slot-scope="scope">
              <el-input v-model="scope.row.itemName" size="small" placeholder="品名" />
            </template>
          </el-table-column>
          <el-table-column label="规格" width="100">
            <template slot-scope="scope">
              <el-input v-model="scope.row.specification" size="small" placeholder="规格" />
            </template>
          </el-table-column>
          <el-table-column label="单位" width="80">
            <template slot-scope="scope">
              <el-input v-model="scope.row.unit" size="small" placeholder="单位" />
            </template>
          </el-table-column>
          <el-table-column label="数量" width="100">
            <template slot-scope="scope">
              <el-input-number
                v-model="scope.row.quantity"
                size="small"
                :min="0"
                :precision="2"
                :controls="false"
                @change="calcItemAmount(scope.row)"
                style="width: 100%;"
              />
            </template>
          </el-table-column>
          <el-table-column label="单价" width="110">
            <template slot-scope="scope">
              <el-input-number
                v-model="scope.row.unitPrice"
                size="small"
                :min="0"
                :precision="2"
                :controls="false"
                @change="calcItemAmount(scope.row)"
                style="width: 100%;"
              />
            </template>
          </el-table-column>
          <el-table-column label="金额" width="110">
            <template slot-scope="scope">
              <span>{{ formatMoney(scope.row.amount) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="税率(%)" width="90">
            <template slot-scope="scope">
              <el-input-number
                v-model="scope.row.taxRate"
                size="small"
                :min="0"
                :max="100"
                :precision="2"
                :controls="false"
                @change="calcItemAmount(scope.row)"
                style="width: 100%;"
              />
            </template>
          </el-table-column>
          <el-table-column label="税额" width="100">
            <template slot-scope="scope">
              <span>{{ formatMoney(scope.row.taxAmount) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="60" align="center">
            <template slot-scope="scope">
              <el-button
                size="mini"
                type="text"
                icon="el-icon-delete"
                style="color: #f5222d;"
                @click="removeItem(scope.$index)"
              ></el-button>
            </template>
          </el-table-column>
        </el-table>
        <div class="items-footer">
          <el-button size="small" type="primary" plain icon="el-icon-plus" @click="addItem">添加行</el-button>
          <span class="items-total">合计金额: <b>{{ formatMoney(form.totalAmount) }}</b></span>
        </div>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="submitForm">确 定</el-button>
        <el-button @click="cancel">取 消</el-button>
      </div>
    </el-dialog>

    <!-- 查看详情对话框 -->
    <el-dialog title="单据详情" :visible.sync="viewOpen" width="800px" append-to-body>
      <el-descriptions :column="2" border size="medium">
        <el-descriptions-item label="单据标题">{{ viewForm.title }}</el-descriptions-item>
        <el-descriptions-item label="单据号">{{ viewForm.documentNo }}</el-descriptions-item>
        <el-descriptions-item label="单据类型">{{ formatDocumentType(viewForm.documentType) }}</el-descriptions-item>
        <el-descriptions-item label="收支方向">
          <el-tag :type="viewForm.direction === '1' ? 'success' : 'danger'" size="small">
            {{ viewForm.direction === '1' ? '收入' : '支出' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="交易对方">{{ viewForm.counterparty }}</el-descriptions-item>
        <el-descriptions-item label="币种">{{ viewForm.currency }}</el-descriptions-item>
        <el-descriptions-item label="总金额">
          <span :style="{ color: viewForm.direction === '1' ? '#52c41a' : '#f5222d', fontWeight: 'bold' }">
            {{ formatMoney(viewForm.totalAmount) }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="付款状态">
          <el-tag :type="paymentStatusTagType(viewForm.paymentStatus)" size="small">
            {{ formatPaymentStatus(viewForm.paymentStatus) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="来源">{{ formatSource(viewForm.source) }}</el-descriptions-item>
        <el-descriptions-item label="单据日期">{{ viewForm.documentDate }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ viewForm.remark }}</el-descriptions-item>
      </el-descriptions>

      <div class="section-title" style="margin-top: 20px;">明细项</div>
      <el-table :data="viewForm.items" border size="small">
        <el-table-column label="品名" align="center" prop="itemName" />
        <el-table-column label="规格" align="center" prop="specification" />
        <el-table-column label="单位" align="center" prop="unit" />
        <el-table-column label="数量" align="center" prop="quantity" />
        <el-table-column label="单价" align="center">
          <template slot-scope="scope">{{ formatMoney(scope.row.unitPrice) }}</template>
        </el-table-column>
        <el-table-column label="金额" align="center">
          <template slot-scope="scope">{{ formatMoney(scope.row.amount) }}</template>
        </el-table-column>
        <el-table-column label="税率(%)" align="center" prop="taxRate" />
        <el-table-column label="税额" align="center">
          <template slot-scope="scope">{{ formatMoney(scope.row.taxAmount) }}</template>
        </el-table-column>
      </el-table>
      <div class="items-footer" style="justify-content: flex-end;">
        <span class="items-total">合计金额: <b>{{ formatMoney(viewForm.totalAmount) }}</b></span>
      </div>

      <div slot="footer" class="dialog-footer">
        <el-button @click="viewOpen = false">关 闭</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listDocument, getDocument, addDocument, updateDocument, delDocument, getDocumentStatistics } from "@/api/finance/document";

export default {
  name: "FinanceDocument",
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
      // 单据表格数据
      documentList: [],
      // 弹出层标题
      title: "",
      // 是否显示弹出层
      open: false,
      // 查看详情弹出层
      viewOpen: false,
      // 查看详情表单
      viewForm: {},
      // 日期范围
      dateRange: [],
      // 统计数据
      statistics: {
        totalCount: 0,
        totalIncome: 0,
        totalExpense: 0,
        netAmount: 0
      },
      // 单据类型选项
      documentTypeOptions: [
        { value: 'contract', label: '合同' },
        { value: 'invoice', label: '发票' },
        { value: 'receipt', label: '收据' },
        { value: 'bank_statement', label: '银行流水' },
        { value: 'payroll', label: '工资单' }
      ],
      // 收支方向选项
      directionOptions: [
        { value: '0', label: '支出' },
        { value: '1', label: '收入' }
      ],
      // 付款状态选项
      paymentStatusOptions: [
        { value: '0', label: '未付' },
        { value: '1', label: '部分付款' },
        { value: '2', label: '已付' }
      ],
      // 查询参数
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        documentType: undefined,
        direction: undefined,
        paymentStatus: undefined,
        counterparty: undefined
      },
      // 表单参数
      form: {},
      // 表单校验
      rules: {
        documentType: [
          { required: true, message: "单据类型不能为空", trigger: "change" }
        ],
        direction: [
          { required: true, message: "收支方向不能为空", trigger: "change" }
        ],
        title: [
          { required: true, message: "单据标题不能为空", trigger: "blur" }
        ],
        documentNo: [
          { required: true, message: "单据号不能为空", trigger: "blur" }
        ],
        counterparty: [
          { required: true, message: "交易对方不能为空", trigger: "blur" }
        ],
        documentDate: [
          { required: true, message: "单据日期不能为空", trigger: "change" }
        ],
        paymentStatus: [
          { required: true, message: "付款状态不能为空", trigger: "change" }
        ]
      }
    };
  },
  created() {
    this.getList();
    this.getStatistics();
  },
  methods: {
    /** 查询单据列表 */
    getList() {
      this.loading = true;
      listDocument(this.addDateRange(this.queryParams, this.dateRange)).then(response => {
        this.documentList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    /** 获取统计数据 */
    getStatistics() {
      getDocumentStatistics().then(response => {
        this.statistics = response.data || this.statistics;
      });
    },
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
    /** 格式化来源 */
    formatSource(value) {
      const map = { 'manual': '手动', 'erp': 'ERP', 'api': 'API' };
      return map[value] || value || '手动';
    },
    /** 计算明细行金额 */
    calcItemAmount(row) {
      const quantity = Number(row.quantity) || 0;
      const unitPrice = Number(row.unitPrice) || 0;
      const taxRate = Number(row.taxRate) || 0;
      row.amount = parseFloat((quantity * unitPrice).toFixed(2));
      row.taxAmount = parseFloat((row.amount * taxRate / 100).toFixed(2));
      this.calcTotalAmount();
    },
    /** 计算总金额 */
    calcTotalAmount() {
      let total = 0;
      if (this.form.items && this.form.items.length) {
        this.form.items.forEach(item => {
          total += Number(item.amount) || 0;
        });
      }
      this.$set(this.form, 'totalAmount', parseFloat(total.toFixed(2)));
    },
    /** 添加明细行 */
    addItem() {
      if (!this.form.items) {
        this.$set(this.form, 'items', []);
      }
      this.form.items.push({
        itemName: '',
        specification: '',
        unit: '',
        quantity: undefined,
        unitPrice: undefined,
        amount: 0,
        taxRate: undefined,
        taxAmount: 0
      });
    },
    /** 删除明细行 */
    removeItem(index) {
      this.form.items.splice(index, 1);
      this.calcTotalAmount();
    },
    // 取消按钮
    cancel() {
      this.open = false;
      this.reset();
    },
    // 表单重置
    reset() {
      this.form = {
        documentId: undefined,
        documentType: undefined,
        direction: '0',
        title: undefined,
        documentNo: undefined,
        counterparty: undefined,
        currency: 'CNY',
        documentDate: undefined,
        paymentStatus: '0',
        totalAmount: 0,
        attachment: undefined,
        remark: undefined,
        items: []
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
      this.ids = selection.map(item => item.documentId);
      this.single = selection.length != 1;
      this.multiple = !selection.length;
    },
    /** 新增按钮操作 */
    handleAdd() {
      this.reset();
      this.open = true;
      this.title = "添加单据";
    },
    /** 修改按钮操作 */
    handleUpdate(row) {
      this.reset();
      const documentId = row.documentId || this.ids;
      getDocument(documentId).then(response => {
        this.form = response.data;
        if (!this.form.items) {
          this.$set(this.form, 'items', []);
        }
        this.open = true;
        this.title = "修改单据";
      });
    },
    /** 查看详情 */
    handleView(row) {
      getDocument(row.documentId).then(response => {
        this.viewForm = response.data;
        if (!this.viewForm.items) {
          this.viewForm.items = [];
        }
        this.viewOpen = true;
      });
    },
    /** 提交按钮 */
    submitForm: function() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.documentId != undefined) {
            updateDocument(this.form).then(response => {
              this.$modal.msgSuccess("修改成功");
              this.open = false;
              this.getList();
              this.getStatistics();
            });
          } else {
            addDocument(this.form).then(response => {
              this.$modal.msgSuccess("新增成功");
              this.open = false;
              this.getList();
              this.getStatistics();
            });
          }
        }
      });
    },
    /** 删除按钮操作 */
    handleDelete(row) {
      const documentIds = row.documentId || this.ids;
      this.$modal.confirm('是否确认删除单据编号为"' + documentIds + '"的数据项?').then(function() {
        return delDocument(documentIds);
      }).then(() => {
        this.getList();
        this.getStatistics();
        this.$modal.msgSuccess("删除成功");
      }).catch(() => {});
    },
    /** 导出按钮操作 */
    handleExport() {
      this.download('finance/document/export', {
        ...this.queryParams
      }, `finance_document_${new Date().getTime()}.xlsx`);
    }
  }
};
</script>

<style scoped>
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
.section-title {
  font-size: 15px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 16px;
  padding-left: 10px;
  border-left: 3px solid #409eff;
}
.items-table {
  margin-bottom: 10px;
}
.items-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 10px;
  margin-bottom: 10px;
}
.items-total {
  font-size: 14px;
  color: #606266;
}
.items-total b {
  font-size: 16px;
  color: #303133;
}
</style>
