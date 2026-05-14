<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="样地数量" prop="sampleCount">
          <el-input-number v-model="queryParams.sampleCount" placeholder="请输入样地数量" clearable @keyup.enter.native="handleQuery" :min="0" />
        </el-form-item>
        <el-form-item label="调查人" prop="surveyor">
          <el-input v-model="queryParams.surveyor" placeholder="请输入调查人" clearable @keyup.enter.native="handleQuery" />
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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestVolumeEstimation:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestVolumeEstimation:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestVolumeEstimation:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestVolumeEstimation:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="estimationList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="估算ID" align="center" prop="estimationId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="样地数量" align="center" prop="sampleCount" />
        <el-table-column label="平均树高(m)" align="center" prop="avgHeight" />
        <el-table-column label="平均胸径(cm)" align="center" prop="avgDbh" />
        <el-table-column label="林分密度(株/亩)" align="center" prop="standDensity" />
        <el-table-column label="亩蓄积量(m³/亩)" align="center" prop="volumePerMu" />
        <el-table-column label="公顷蓄积量(m³/ha)" align="center" prop="volumePerHectare" />
        <el-table-column label="总蓄积量(m³)" align="center" prop="totalVolume" />
        <el-table-column label="年生长量(m³/亩)" align="center" prop="annualGrowth" />
        <el-table-column label="生长率(%)" align="center" prop="growthRate" />
        <el-table-column label="调查日期" align="center" prop="surveyDate" width="120" />
        <el-table-column label="调查人" align="center" prop="surveyor" />
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestVolumeEstimation:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestVolumeEstimation:remove']">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <pagination v-show="total>0" :total="total" :page.sync="queryParams.pageNum" :limit.sync="queryParams.pageSize" @pagination="getList" />
    </el-card>

    <el-dialog :title="title" :visible.sync="open" width="800px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="140px">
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
            <el-form-item label="样地数量" prop="sampleCount">
              <el-input-number v-model="form.sampleCount" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="平均树高(m)" prop="avgHeight">
              <el-input-number v-model="form.avgHeight" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="平均胸径(cm)" prop="avgDbh">
              <el-input-number v-model="form.avgDbh" :min="0" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="林分密度(株/亩)" prop="standDensity">
              <el-input-number v-model="form.standDensity" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="亩蓄积量(m³/亩)" prop="volumePerMu">
              <el-input-number v-model="form.volumePerMu" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="公顷蓄积量(m³/ha)" prop="volumePerHectare">
              <el-input-number v-model="form.volumePerHectare" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="总蓄积量(m³)" prop="totalVolume">
              <el-input-number v-model="form.totalVolume" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="年生长量(m³/亩)" prop="annualGrowth">
              <el-input-number v-model="form.annualGrowth" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="生长率(%)" prop="growthRate">
              <el-input-number v-model="form.growthRate" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="调查日期" prop="surveyDate">
              <el-date-picker v-model="form.surveyDate" type="date" value-format="yyyy-MM-dd" placeholder="选择调查日期" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="调查人" prop="surveyor">
              <el-input v-model="form.surveyor" placeholder="请输入调查人" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="自然灾害名称" prop="naturalDisasterName">
              <el-input v-model="form.naturalDisasterName" placeholder="请输入自然灾害名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="灾害面积(亩)" prop="naturalDisasterArea">
              <el-input-number v-model="form.naturalDisasterArea" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="病害名称" prop="diseaseName">
              <el-input v-model="form.diseaseName" placeholder="请输入病害名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="病害面积(亩)" prop="diseaseArea">
              <el-input-number v-model="form.diseaseArea" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="虫害名称" prop="pestName">
              <el-input v-model="form.pestName" placeholder="请输入虫害名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="虫害面积(亩)" prop="pestArea">
              <el-input-number v-model="form.pestArea" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="图片" prop="images">
              <image-upload v-model="form.images" :limit="5" />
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
import { listForestVolumeEstimation, getForestVolumeEstimation, delForestVolumeEstimation, addForestVolumeEstimation, updateForestVolumeEstimation } from "@/api/agriculture/forestVolumeEstimation";
import { listLand } from "@/api/agriculture/land";
import ImageUpload from "@/components/ImageUpload";

export default {
  name: "ForestVolumeEstimation",
  components: { ImageUpload },
  data() {
    return {
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      estimationList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null, sampleCount: null, surveyor: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        surveyDate: [{ required: true, message: "调查日期不能为空", trigger: "change" }]
      }
    };
  },
  created() { this.getList(); this.getLandList(); },
  methods: {
    getLandList() { listLand({ pageNum: 1, pageSize: 1000 }).then(response => { this.landOptions = response.rows; }); },
    getList() {
      this.loading = true;
      listForestVolumeEstimation(this.queryParams).then(response => { this.estimationList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { estimationId: null, landId: null, landName: null, sampleCount: null, avgHeight: null, avgDbh: null, standDensity: null, volumePerMu: null, volumePerHectare: null, totalVolume: null, annualGrowth: null, growthRate: null, naturalDisasterName: null, naturalDisasterArea: null, diseaseName: null, diseaseArea: null, pestName: null, pestArea: null, surveyor: null, surveyDate: null, images: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.estimationId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加蓄积量估算信息"; },
    handleUpdate(row) {
      this.reset();
      const estimationId = row.estimationId || this.ids;
      getForestVolumeEstimation(estimationId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改蓄积量估算信息"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.estimationId != null) { updateForestVolumeEstimation(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestVolumeEstimation(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const estimationIds = row.estimationId || this.ids;
      this.$modal.confirm('是否确认删除蓄积量估算信息编号为"' + estimationIds + '"的数据项？').then(() => { return delForestVolumeEstimation(estimationIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestVolumeEstimation/export', { ...this.queryParams }, `forestVolumeEstimation_${new Date().getTime()}.xlsx`);
      }).catch(() => {});
    }
  }
};
</script>