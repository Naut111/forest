<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="树种名称" prop="speciesName">
          <el-input v-model="queryParams.speciesName" placeholder="请输入树种名称" clearable @keyup.enter.native="handleQuery" />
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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestPlanting:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestPlanting:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestPlanting:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestPlanting:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="plantingList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="种植ID" align="center" prop="plantingId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="树种名称" align="center" prop="speciesName" />
        <el-table-column label="苗木类型" align="center" prop="seedlingType" />
        <el-table-column label="苗龄" align="center" prop="seedlingAge" />
        <el-table-column label="苗木数量" align="center" prop="seedlingCount" />
        <el-table-column label="栽植方式" align="center" prop="plantingMethod" />
        <el-table-column label="栽植时间" align="center" width="180">
          <template slot-scope="scope">
            <span>{{ scope.row.plantingStartDate }} 至 {{ scope.row.plantingEndDate }}</span>
          </template>
        </el-table-column>
        <el-table-column label="行距(m)" align="center" prop="rowSpacing" />
        <el-table-column label="株距(m)" align="center" prop="plantSpacing" />
        <el-table-column label="栽植密度(株/亩)" align="center" prop="plantingDensity" />
        <el-table-column label="实际面积(亩)" align="center" prop="actualArea" />
        <el-table-column label="作业人员" align="center" prop="operatorName" />
        <el-table-column label="联系电话" align="center" prop="operatorPhone" />
        <el-table-column label="监管人员" align="center" prop="supervisorName" />
        <el-table-column label="现场照片" align="center" prop="plantingImages" width="100">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-picture-outline" @click="handleViewImages(scope.row.plantingImages)">查看</el-button>
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestPlanting:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestPlanting:remove']">删除</el-button>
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
            <el-form-item label="树种名称" prop="speciesName">
              <el-input v-model="form.speciesName" placeholder="请输入树种名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="苗木类型" prop="seedlingType">
              <el-input v-model="form.seedlingType" placeholder="请输入苗木类型" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="苗龄" prop="seedlingAge">
              <el-input v-model="form.seedlingAge" placeholder="请输入苗龄" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="苗木数量" prop="seedlingCount">
              <el-input-number v-model="form.seedlingCount" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="栽植方式" prop="plantingMethod">
              <el-input v-model="form.plantingMethod" placeholder="请输入栽植方式" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="栽植密度(株/亩)" prop="plantingDensity">
              <el-input-number v-model="form.plantingDensity" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="行距(m)" prop="rowSpacing">
              <el-input-number v-model="form.rowSpacing" :min="0" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="株距(m)" prop="plantSpacing">
              <el-input-number v-model="form.plantSpacing" :min="0" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="开始日期" prop="plantingStartDate">
              <el-date-picker v-model="form.plantingStartDate" type="date" value-format="yyyy-MM-dd" placeholder="选择开始日期" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束日期" prop="plantingEndDate">
              <el-date-picker v-model="form.plantingEndDate" type="date" value-format="yyyy-MM-dd" placeholder="选择结束日期" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="实际面积(亩)" prop="actualArea">
              <el-input-number v-model="form.actualArea" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="作业人员" prop="operatorName">
              <el-input v-model="form.operatorName" placeholder="请输入作业人员" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="联系电话" prop="operatorPhone">
              <el-input v-model="form.operatorPhone" placeholder="请输入联系电话" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="监管人员" prop="supervisorName">
              <el-input v-model="form.supervisorName" placeholder="请输入监管人员" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="现场照片" prop="plantingImages">
              <image-upload v-model="form.plantingImages" :limit="5" />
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

    <el-dialog title="种植照片" :visible.sync="imageDialogVisible" width="800px" append-to-body>
      <div class="image-preview-container">
        <div v-for="(img, index) in previewImages" :key="index" class="image-item">
          <el-image :src="baseUrl + img" :preview-src-list="[baseUrl + img]" fit="cover" class="image-thumb" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listForestPlanting, getForestPlanting, delForestPlanting, addForestPlanting, updateForestPlanting } from "@/api/agriculture/forestPlanting";
import { listLand } from "@/api/agriculture/land";
import ImageUpload from "@/components/ImageUpload";

export default {
  name: "ForestPlanting",
  components: { ImageUpload },
  data() {
    return {
      baseUrl: process.env.VUE_APP_BASE_API,
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      plantingList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null, speciesName: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        speciesName: [{ required: true, message: "树种名称不能为空", trigger: "blur" }],
        plantingStartDate: [{ required: true, message: "开始日期不能为空", trigger: "change" }],
        plantingEndDate: [{ required: true, message: "结束日期不能为空", trigger: "change" }]
      },
      imageDialogVisible: false, previewImages: []
    };
  },
  created() { this.getList(); this.getLandList(); },
  methods: {
    getLandList() { listLand({ pageNum: 1, pageSize: 1000 }).then(response => { this.landOptions = response.rows; }); },
    getList() {
      this.loading = true;
      listForestPlanting(this.queryParams).then(response => { this.plantingList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { plantingId: null, landId: null, landName: null, speciesId: null, speciesName: null, seedlingType: null, seedlingAge: null, seedlingCount: null, plantingStartDate: null, plantingEndDate: null, plantingMethod: null, rowSpacing: null, plantSpacing: null, plantingDensity: null, operatorName: null, operatorPhone: null, supervisorName: null, plantingImages: null, actualArea: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.plantingId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加植树信息"; },
    handleUpdate(row) {
      this.reset();
      const plantingId = row.plantingId || this.ids;
      getForestPlanting(plantingId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改植树信息"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.plantingId != null) { updateForestPlanting(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestPlanting(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const plantingIds = row.plantingId || this.ids;
      this.$modal.confirm('是否确认删除植树信息编号为"' + plantingIds + '"的数据项？').then(() => { return delForestPlanting(plantingIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestPlanting/export', { ...this.queryParams }, `forestPlanting_${new Date().getTime()}.xlsx`);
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