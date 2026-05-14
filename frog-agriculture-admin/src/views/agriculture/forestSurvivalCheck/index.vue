<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="样方数量" prop="sampleCount">
          <el-input-number v-model="queryParams.sampleCount" placeholder="请输入样方数量" clearable @keyup.enter.native="handleQuery" :min="0" />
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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestSurvivalCheck:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestSurvivalCheck:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestSurvivalCheck:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestSurvivalCheck:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="checkList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="检查ID" align="center" prop="checkId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="样方数量" align="center" prop="sampleCount" />
        <el-table-column label="样方面积(㎡)" align="center" prop="sampleArea" />
        <el-table-column label="总栽植株数" align="center" prop="totalPlanted" />
        <el-table-column label="成活株数" align="center" prop="survivedCount" />
        <el-table-column label="成活率(%)" align="center" prop="survivalRate" />
        <el-table-column label="死亡原因分析" align="center" prop="deathCause" />
        <el-table-column label="是否需要补植" align="center" prop="replantNeeded" />
        <el-table-column label="建议补植株数" align="center" prop="replantCount" />
        <el-table-column label="调查日期" align="center" prop="surveyDate" width="120" />
        <el-table-column label="调查人" align="center" prop="surveyor" />
        <el-table-column label="图片" align="center" prop="images" width="100">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-picture-outline" @click="handleViewImages(scope.row.images)">查看</el-button>
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestSurvivalCheck:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestSurvivalCheck:remove']">删除</el-button>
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
            <el-form-item label="样方数量" prop="sampleCount">
              <el-input-number v-model="form.sampleCount" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="样方面积(㎡)" prop="sampleArea">
              <el-input-number v-model="form.sampleArea" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="总栽植株数" prop="totalPlanted">
              <el-input-number v-model="form.totalPlanted" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="成活株数" prop="survivedCount">
              <el-input-number v-model="form.survivedCount" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="成活率(%)" prop="survivalRate">
              <el-input-number v-model="form.survivalRate" :min="0" :max="100" :precision="1" style="width: 100%" />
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
            <el-form-item label="是否需要补植" prop="replantNeeded">
              <el-select v-model="form.replantNeeded" placeholder="请选择" style="width: 100%">
                <el-option label="是" value="是" />
                <el-option label="否" value="否" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="建议补植株数" prop="replantCount">
              <el-input-number v-model="form.replantCount" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="死亡原因分析" prop="deathCause">
              <el-input v-model="form.deathCause" type="textarea" placeholder="请输入死亡原因分析" />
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
import { listForestSurvivalCheck, getForestSurvivalCheck, delForestSurvivalCheck, addForestSurvivalCheck, updateForestSurvivalCheck } from "@/api/agriculture/forestSurvivalCheck";
import { listLand } from "@/api/agriculture/land";
import ImageUpload from "@/components/ImageUpload";

export default {
  name: "ForestSurvivalCheck",
  components: { ImageUpload },
  data() {
    return {
      baseUrl: process.env.VUE_APP_BASE_API,
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      checkList: [], title: "", open: false, landOptions: [],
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
      listForestSurvivalCheck(this.queryParams).then(response => { this.checkList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { checkId: null, landId: null, landName: null, sampleCount: null, sampleArea: null, totalPlanted: null, survivedCount: null, survivalRate: null, deathCause: null, replantNeeded: null, replantCount: null, surveyor: null, surveyDate: null, images: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.checkId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加成活率检查信息"; },
    handleUpdate(row) {
      this.reset();
      const checkId = row.checkId || this.ids;
      getForestSurvivalCheck(checkId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改成活率检查信息"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.checkId != null) { updateForestSurvivalCheck(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestSurvivalCheck(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const checkIds = row.checkId || this.ids;
      this.$modal.confirm('是否确认删除成活率检查信息编号为"' + checkIds + '"的数据项？').then(() => { return delForestSurvivalCheck(checkIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestSurvivalCheck/export', { ...this.queryParams }, `forestSurvivalCheck_${new Date().getTime()}.xlsx`);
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