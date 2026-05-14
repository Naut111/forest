<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" :inline="true" v-show="showSearch" label-width="68px">
      <el-form-item label="报表日期" prop="reportDate">
        <el-date-picker
          v-model="queryParams.reportDate"
          type="date"
          value-format="yyyy-MM-dd"
          placeholder="选择报表日期"
          style="width: 240px"
        />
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
          v-hasPermi="['agriculture:assetData:add']"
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
          v-hasPermi="['agriculture:assetData:edit']"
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
          v-hasPermi="['agriculture:assetData:remove']"
        >删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="warning"
          plain
          icon="el-icon-download"
          size="mini"
          @click="handleExport"
          v-hasPermi="['agriculture:assetData:export']"
        >导出</el-button>
      </el-col>
      <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="assetDataList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
      <el-table-column label="项目编码" align="center" prop="itemCode" />
      <el-table-column label="项目名称" align="center" prop="itemName">
        <template slot-scope="scope">
          <span>{{ scope.row.itemName || scope.row.projectName }}</span>
        </template>
      </el-table-column>
      <el-table-column label="项目类型" align="center" prop="itemType">
        <template slot-scope="scope">
          <dict-tag :options="dict.type.agriculture_item_type" :value="scope.row.itemType"/>
        </template>
      </el-table-column>
      <el-table-column label="本期金额" align="center" prop="currentAmount">
        <template slot-scope="scope">
          <span>{{ formatNumber(scope.row.currentAmount) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="上期金额" align="center" prop="previousAmount">
        <template slot-scope="scope">
          <span>{{ formatNumber(scope.row.previousAmount) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="本年累计" align="center" prop="yearAccumulated">
        <template slot-scope="scope">
          <span>{{ formatNumber(scope.row.yearAccumulated) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="报表日期" align="center" prop="reportDate" width="180">
        <template slot-scope="scope">
          <span>{{ parseTime(scope.row.reportDate, '{y}-{m}-{d}') }}</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width" fixed="right">
        <template slot-scope="scope">
          <el-button
            size="mini"
            type="text"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['agriculture:assetData:edit']"
          >修改</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['agriculture:assetData:remove']"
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

    <!-- 添加或修改资产数据对话框 -->
    <el-dialog :title="title" :visible.sync="open" width="800px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="项目类型" prop="itemType">
          <el-select v-model="form.itemType" placeholder="请选择项目类型">
            <el-option label="经营活动" value="0" />
            <el-option label="投资活动" value="1" />
            <el-option label="筹资活动" value="2" />
          </el-select>
        </el-form-item>

        <el-form-item label="项目编码" prop="itemCode">
          <el-input v-model="form.itemCode" placeholder="请输入项目编码" />
        </el-form-item>

        <el-form-item label="项目名称" prop="itemName">
          <el-input v-model="form.itemName" placeholder="请输入项目名称" />
        </el-form-item>

        <el-form-item label="报表日期" prop="reportDate">
          <el-date-picker
            v-model="form.reportDate"
            type="date"
            value-format="yyyy-MM-dd"
            placeholder="选择报表日期"
            style="width: 100%"
          />
        </el-form-item>

        <el-divider content-position="center">金额信息</el-divider>

        <el-row>
          <el-col :span="12">
            <el-form-item label="本期金额" prop="currentAmount">
              <el-input-number
                v-model="form.currentAmount"
                :min="0"
                :precision="2"
                :step="0.01"
                style="width: 100%"
                placeholder="0.00"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="上期金额" prop="previousAmount">
              <el-input-number
                v-model="form.previousAmount"
                :min="0"
                :precision="2"
                :step="0.01"
                style="width: 100%"
                placeholder="0.00"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row>
          <el-col :span="24">
            <el-form-item label="本年累计" prop="yearAccumulated">
              <el-input-number
                v-model="form.yearAccumulated"
                :min="0"
                :precision="2"
                :step="0.01"
                style="width: 100%"
                placeholder="0.00"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="备注" prop="remark">
          <el-input v-model="form.remark" type="textarea" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="submitForm">确 定</el-button>
        <el-button @click="cancel">取 消</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listAssetData, getAssetData, delAssetData, addAssetData, updateAssetData } from "@/api/agriculture/assetData";

export default {
  name: "AssetData",
  dicts: ['agriculture_item_type'],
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
      // 显示搜索条
      showSearch: true,
      // 总条数
      total: 0,
      // 资产数据表格数据
      assetDataList: [],
      // 弹出层标题
      title: "",
      // 是否显示弹出层
      open: false,
      // 查询参数
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        reportDate: null
      },
      // 表单参数
      form: {},
      // 表单校验
      rules: {
        itemType: [
          { required: true, message: "项目类型不能为空", trigger: "change" }
        ],
        itemName: [
          { required: true, message: "项目名称不能为空", trigger: "blur" }
        ],
        reportDate: [
          { required: true, message: "报表日期不能为空", trigger: "change" }
        ]
      }
    };
  },
  created() {
    this.getList();
  },
  methods: {
    /** 查询资产数据列表 */
    getList() {
      this.loading = true;
      listAssetData(this.queryParams).then(response => {
        this.assetDataList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    // 取消按钮
    cancel() {
      this.open = false;
      this.reset();
    },
    // 表单重置
    reset() {
      this.form = {
        assetId: null,
        projectId: null,
        projectName: null,
        itemCode: null,
        itemName: null,
        itemType: null,
        currentAmount: null,
        previousAmount: null,
        yearAccumulated: null,
        parentId: null,
        sortOrder: null,
        reportDate: null,
        remark: null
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
      this.resetForm("queryForm");
      this.handleQuery();
    },
    // 多选框选中数据
    handleSelectionChange(selection) {
      this.ids = selection.map(item => item.assetId);
      this.single = selection.length !== 1;
      this.multiple = !selection.length;
    },
    /** 新增按钮操作 */
    handleAdd() {
      this.reset();
      this.open = true;
      this.title = "添加资产数据";
    },
    /** 修改按钮操作 */
    handleUpdate(row) {
      this.reset();
      const assetId = row.assetId || this.ids[0];
      getAssetData(assetId).then(response => {
        this.form = response.data;
        this.open = true;
        this.title = "修改资产数据";
      });
    },
    /** 提交按钮 */
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.assetId != null) {
            updateAssetData(this.form).then(response => {
              this.$modal.msgSuccess("修改成功");
              this.open = false;
              this.getList();
            });
          } else {
            addAssetData(this.form).then(response => {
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
      const assetIds = row.assetId || this.ids;
      this.$modal.confirm('是否确认删除资产数据编号为"' + assetIds + '"的数据项？').then(() => {
        return delAssetData(assetIds);
      }).then(() => {
        this.getList();
        this.$modal.msgSuccess("删除成功");
      }).catch(() => {});
    },
    /** 导出按钮操作 */
    handleExport() {
      this.$modal.confirm('是否确认导出所有资产数据数据项？').then(() => {
        return this.download('agriculture/assetData/export', {
          ...this.queryParams
        }, `asset_data_${new Date().getTime()}.xlsx`);
      }).catch(() => {});
    },
    /** 格式化金额 */
    formatNumber(value) {
      if (!value && value !== 0) {
        return '';
      }
      return Number(value).toLocaleString('zh-CN', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
      });
    }
  }
};
</script>
