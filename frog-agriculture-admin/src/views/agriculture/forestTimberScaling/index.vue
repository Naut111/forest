<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="树种" prop="speciesName">
          <el-input v-model="queryParams.speciesName" placeholder="请输入树种" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="检尺人" prop="surveyor">
          <el-input v-model="queryParams.surveyor" placeholder="请输入检尺人" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" icon="el-icon-search" size="mini" @click="handleQuery">搜索</el-button>
          <el-button icon="el-icon-refresh" size="mini" @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <el-row :gutter="10" class="mb8">
        <el-col :span="1.5">
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestTimberScaling:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestTimberScaling:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestTimberScaling:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestTimberScaling:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="scalingList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="检尺ID" align="center" prop="scalingId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="树种" align="center" prop="speciesName" />
        <el-table-column label="材种等级" align="center" prop="logGrade" />
        <el-table-column label="材长(m)" align="center" prop="logLength" />
        <el-table-column label="检尺径(cm)" align="center" prop="logDiameter" />
        <el-table-column label="根数" align="center" prop="logCount" />
        <el-table-column label="单根材积(m³)" align="center" prop="logVolume" />
        <el-table-column label="总材积(m³)" align="center" prop="totalVolume" />
        <el-table-column label="用途" align="center" prop="usage" />
        <el-table-column label="检尺日期" align="center" prop="surveyDate" width="120" />
        <el-table-column label="检尺人" align="center" prop="surveyor" />
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestTimberScaling:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestTimberScaling:remove']">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <pagination v-show="total>0" :total="total" :page.sync="queryParams.pageNum" :limit.sync="queryParams.pageSize" @pagination="getList" />
    </el-card>

    <el-dialog :title="title" :visible.sync="open" width="800px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="120px">
        <el-row>
          <el-col :span="24">
            <el-form-item label="选择林地" prop="landId">
              <el-select v-model="form.landId" placeholder="请选择林地" filterable style="width: 100%" @change="handleLandChange">
                <el-option v-for="item in landOptions" :key="item.landId" :label="item.landName" :value="item.landId" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="树种" prop="speciesName">
              <el-input v-model="form.speciesName" placeholder="请输入树种" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="材种等级" prop="logGrade">
              <el-select v-model="form.logGrade" placeholder="请选择材种等级" style="width: 100%">
                <el-option label="特级" value="特级" />
                <el-option label="一级" value="一级" />
                <el-option label="二级" value="二级" />
                <el-option label="三级" value="三级" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="材长(m)" prop="logLength">
              <el-input-number v-model="form.logLength" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="检尺径(cm)" prop="logDiameter">
              <el-input-number v-model="form.logDiameter" :min="0" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="根数" prop="logCount">
              <el-input-number v-model="form.logCount" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="单根材积(m³)" prop="logVolume">
              <el-input-number v-model="form.logVolume" :min="0" :precision="3" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="总材积(m³)" prop="totalVolume">
              <el-input-number v-model="form.totalVolume" :min="0" :precision="3" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="用途" prop="usage">
              <el-input v-model="form.usage" placeholder="请输入用途" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="检尺日期" prop="surveyDate">
              <el-date-picker v-model="form.surveyDate" type="date" value-format="yyyy-MM-dd" placeholder="选择检尺日期" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="检尺人" prop="surveyor">
              <el-input v-model="form.surveyor" placeholder="请输入检尺人" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="备注" prop="remark">
              <el-input v-model="form.remark" type="textarea" placeholder="请输入备注" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="submitForm">确 定</el-button>
        <el-button @click="cancel">取 消</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listForestTimberScaling, getForestTimberScaling, delForestTimberScaling, addForestTimberScaling, updateForestTimberScaling } from "@/api/agriculture/forestTimberScaling";
import { listLand } from "@/api/agriculture/land";

export default {
  name: "ForestTimberScaling",
  data() {
    return {
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      scalingList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null, speciesName: null, surveyor: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        surveyDate: [{ required: true, message: "检尺日期不能为空", trigger: "change" }]
      }
    };
  },
  created() { this.getList(); this.getLandList(); },
  methods: {
    getLandList() { listLand({ pageNum: 1, pageSize: 1000 }).then(response => { this.landOptions = response.rows; }); },
    getList() {
      this.loading = true;
      listForestTimberScaling(this.queryParams).then(response => { this.scalingList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { scalingId: null, harvestId: null, landId: null, landName: null, speciesName: null, logGrade: null, logLength: null, logDiameter: null, logCount: null, logVolume: null, totalVolume: null, usage: null, surveyor: null, surveyDate: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.scalingId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加木材检尺信息"; },
    handleUpdate(row) {
      this.reset();
      const scalingId = row.scalingId || this.ids;
      getForestTimberScaling(scalingId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改木材检尺信息"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.scalingId != null) { updateForestTimberScaling(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestTimberScaling(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const scalingIds = row.scalingId || this.ids;
      this.$modal.confirm('是否确认删除木材检尺信息编号为"' + scalingIds + '"的数据项？').then(() => { return delForestTimberScaling(scalingIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestTimberScaling/export', { ...this.queryParams }, `forestTimberScaling_${new Date().getTime()}.xlsx`);
      }).catch(() => {});
    }
  }
};
</script>