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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestGrowthMeasurement:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestGrowthMeasurement:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestGrowthMeasurement:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestGrowthMeasurement:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="measurementList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="测量ID" align="center" prop="measurementId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="样地数量" align="center" prop="sampleCount" />
        <el-table-column label="平均树高(m)" align="center" prop="avgHeight" />
        <el-table-column label="平均胸径(cm)" align="center" prop="avgDbh" />
        <el-table-column label="平均冠幅(m)" align="center" prop="avgCrownWidth" />
        <el-table-column label="树高年生长量(m)" align="center" prop="heightGrowth" />
        <el-table-column label="胸径年生长量(cm)" align="center" prop="dbhGrowth" />
        <el-table-column label="病虫害情况" align="center" prop="pestDiseaseStatus" />
        <el-table-column label="杂草情况" align="center" prop="weedStatus" />
        <el-table-column label="自然灾害" align="center" prop="naturalDisaster" />
        <el-table-column label="调查日期" align="center" prop="surveyDate" width="120" />
        <el-table-column label="调查人" align="center" prop="surveyor" />
        <el-table-column label="病虫害照片" align="center" prop="pestDiseaseImages" width="100">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-picture-outline" @click="handleViewImages(scope.row.pestDiseaseImages)">查看</el-button>
          </template>
        </el-table-column>
        <el-table-column label="杂草照片" align="center" prop="weedImages" width="100">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-picture-outline" @click="handleViewImages(scope.row.weedImages)">查看</el-button>
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestGrowthMeasurement:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestGrowthMeasurement:remove']">删除</el-button>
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
            <el-form-item label="样地数量" prop="sampleCount">
              <el-input-number v-model="form.sampleCount" :min="0" style="width: 100%" />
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
            <el-form-item label="平均树高(m)" prop="avgHeight">
              <el-input-number v-model="form.avgHeight" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="平均胸径(cm)" prop="avgDbh">
              <el-input-number v-model="form.avgDbh" :min="0" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="平均冠幅(m)" prop="avgCrownWidth">
              <el-input-number v-model="form.avgCrownWidth" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="树高年生长量(m)" prop="heightGrowth">
              <el-input-number v-model="form.heightGrowth" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="胸径年生长量(cm)" prop="dbhGrowth">
              <el-input-number v-model="form.dbhGrowth" :min="0" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="调查人" prop="surveyor">
              <el-input v-model="form.surveyor" placeholder="请输入调查人" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="病虫害情况" prop="pestDiseaseStatus">
              <el-input v-model="form.pestDiseaseStatus" placeholder="请输入病虫害情况" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="病虫害照片" prop="pestDiseaseImages">
              <image-upload v-model="form.pestDiseaseImages" :limit="5" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="杂草灌木情况" prop="weedStatus">
              <el-input v-model="form.weedStatus" placeholder="请输入杂草灌木情况" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="杂草照片" prop="weedImages">
              <image-upload v-model="form.weedImages" :limit="5" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="自然灾害" prop="naturalDisaster">
              <el-input v-model="form.naturalDisaster" placeholder="请输入自然灾害" />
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

    <el-dialog title="现场照片" :visible.sync="imageDialogVisible" width="800px" append-to-body>
      <div class="image-preview-container">
        <div v-for="(img, index) in previewImages" :key="index" class="image-item">
          <el-image :src="baseUrl + img" :preview-src-list="[baseUrl + img]" fit="cover" class="image-thumb" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listForestGrowthMeasurement, getForestGrowthMeasurement, delForestGrowthMeasurement, addForestGrowthMeasurement, updateForestGrowthMeasurement } from "@/api/agriculture/forestGrowthMeasurement";
import { listLand } from "@/api/agriculture/land";
import ImageUpload from "@/components/ImageUpload";

export default {
  name: "ForestGrowthMeasurement",
  components: { ImageUpload },
  data() {
    return {
      baseUrl: process.env.VUE_APP_BASE_API,
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      measurementList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null, sampleCount: null, surveyor: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        surveyDate: [{ required: true, message: "调查日期不能为空", trigger: "change" }]
      },
      imageDialogVisible: false, previewImages: []
    };
  },
  created() { this.getList(); this.getLandList(); },
  methods: {
    getLandList() { listLand({ pageNum: 1, pageSize: 1000 }).then(response => { this.landOptions = response.rows; }); },
    getList() {
      this.loading = true;
      listForestGrowthMeasurement(this.queryParams).then(response => { this.measurementList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { measurementId: null, landId: null, landName: null, sampleCount: null, avgHeight: null, avgDbh: null, avgCrownWidth: null, heightGrowth: null, dbhGrowth: null, pestDiseaseStatus: null, pestDiseaseImages: null, weedStatus: null, weedImages: null, naturalDisaster: null, surveyor: null, surveyDate: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.measurementId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加生长量测量信息"; },
    handleUpdate(row) {
      this.reset();
      const measurementId = row.measurementId || this.ids;
      getForestGrowthMeasurement(measurementId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改生长量测量信息"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.measurementId != null) { updateForestGrowthMeasurement(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestGrowthMeasurement(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const measurementIds = row.measurementId || this.ids;
      this.$modal.confirm('是否确认删除生长量测量信息编号为"' + measurementIds + '"的数据项？').then(() => { return delForestGrowthMeasurement(measurementIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestGrowthMeasurement/export', { ...this.queryParams }, `forestGrowthMeasurement_${new Date().getTime()}.xlsx`);
      }).catch(() => {});
    },
    handleViewImages(images) { if (!images) { this.$message.warning('暂无图片'); return; } this.previewImages = images.split(','); this.imageDialogVisible = true; }
  }
};
</script>

<style lang="scss" scoped>
.image-preview-container { display: flex; flex-wrap: wrap; gap: 10px; }
.image-preview-container .image-item { width: 200px; height: 200px; }
.image-preview-container .image-item .image-thumb { width: 100%; height: 100%; border-radius: 4px; }
</style>