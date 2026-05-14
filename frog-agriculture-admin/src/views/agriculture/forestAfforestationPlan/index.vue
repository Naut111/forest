<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="造林模式" prop="afforestationMode">
          <el-select v-model="queryParams.afforestationMode" placeholder="请选择造林模式" clearable>
            <el-option label="人工造林" value="人工造林" />
            <el-option label="飞播造林" value="飞播造林" />
            <el-option label="封山育林" value="封山育林" />
          </el-select>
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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestAfforestationPlan:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestAfforestationPlan:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestAfforestationPlan:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestAfforestationPlan:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="planList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="计划ID" align="center" prop="planId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="造林模式" align="center" prop="afforestationMode">
          <template slot-scope="scope">
            <el-tag size="small" :type="getTypeTag(scope.row.afforestationMode)">{{ scope.row.afforestationMode }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="树种名称" align="center" prop="speciesName" />
        <el-table-column label="设计密度(株/亩)" align="center" prop="plantingDensity" />
        <el-table-column label="设计行距(m)" align="center" prop="rowSpacing" />
        <el-table-column label="设计株距(m)" align="center" prop="plantSpacing" />
        <el-table-column label="计划年度" align="center" prop="planYear" width="120" />
        <el-table-column label="计划季节" align="center" prop="planSeason" width="120" />
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestAfforestationPlan:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestAfforestationPlan:remove']">删除</el-button>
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
            <el-form-item label="造林模式" prop="afforestationMode">
              <el-radio-group v-model="form.afforestationMode">
                <el-radio label="人工造林">人工造林</el-radio>
                <el-radio label="飞播造林">飞播造林</el-radio>
                <el-radio label="封山育林">封山育林</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="树种名称" prop="speciesName">
              <el-input v-model="form.speciesName" placeholder="请输入树种名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="设计密度(株/亩)" prop="plantingDensity">
              <el-input-number v-model="form.plantingDensity" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设计行距(m)" prop="rowSpacing">
              <el-input-number v-model="form.rowSpacing" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="设计株距(m)" prop="plantSpacing">
              <el-input-number v-model="form.plantSpacing" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="混交树种" prop="mixedSpecies">
              <el-input v-model="form.mixedSpecies" placeholder="请输入混交树种" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="混交比例" prop="mixedRatio">
              <el-input v-model="form.mixedRatio" placeholder="请输入混交比例" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="计划年度" prop="planYear">
              <el-input-number v-model="form.planYear" :min="2000" :max="2100" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="计划季节" prop="planSeason">
              <el-select v-model="form.planSeason" placeholder="请选择计划季节" style="width: 100%">
                <el-option label="春季" value="春季" />
                <el-option label="夏季" value="夏季" />
                <el-option label="秋季" value="秋季" />
                <el-option label="冬季" value="冬季" />
              </el-select>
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
import { listForestAfforestationPlan, getForestAfforestationPlan, delForestAfforestationPlan, addForestAfforestationPlan, updateForestAfforestationPlan } from "@/api/agriculture/forestAfforestationPlan";
import { listLand } from "@/api/agriculture/land";

export default {
  name: "ForestAfforestationPlan",
  data() {
    return {
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      planList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null, afforestationMode: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        afforestationMode: [{ required: true, message: "造林模式不能为空", trigger: "change" }],
        speciesName: [{ required: true, message: "树种名称不能为空", trigger: "blur" }]
      }
    };
  },
  created() { this.getList(); this.getLandList(); },
  methods: {
    getLandList() { listLand({ pageNum: 1, pageSize: 1000 }).then(response => { this.landOptions = response.rows; }); },
    getList() {
      this.loading = true;
      listForestAfforestationPlan(this.queryParams).then(response => { this.planList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { planId: null, landId: null, landName: null, speciesId: null, speciesName: null, afforestationMode: null, mixedSpecies: null, mixedRatio: null, plantingDensity: null, rowSpacing: null, plantSpacing: null, planYear: null, planSeason: null, planImages: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.planId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加造林计划"; },
    handleUpdate(row) {
      this.reset();
      const planId = row.planId || this.ids;
      getForestAfforestationPlan(planId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改造林计划"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.planId != null) { updateForestAfforestationPlan(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestAfforestationPlan(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const planIds = row.planId || this.ids;
      this.$modal.confirm('是否确认删除造林计划编号为"' + planIds + '"的数据项？').then(() => { return delForestAfforestationPlan(planIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestAfforestationPlan/export', { ...this.queryParams }, `forestAfforestationPlan_${new Date().getTime()}.xlsx`);
      }).catch(() => {});
    },
    getTypeTag(type) { const tagMap = { '人工造林': 'success', '飞播造林': 'warning', '封山育林': 'info' }; return tagMap[type] || ''; }
  }
};
</script>