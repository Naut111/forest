<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestSitePreparation:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestSitePreparation:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestSitePreparation:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestSitePreparation:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="preparationList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="整地ID" align="center" prop="preparationId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="穴规格" align="center" prop="holeSpec" />
        <el-table-column label="穴密度(穴/亩)" align="center" prop="holeDensity" />
        <el-table-column label="总穴数" align="center" prop="totalHoles" />
        <el-table-column label="整地时间" align="center" width="180">
          <template slot-scope="scope">
            <span>{{ scope.row.startDate }} 至 {{ scope.row.endDate }}</span>
          </template>
        </el-table-column>
        <el-table-column label="基肥类型" align="center" prop="baseFertilizerType" />
        <el-table-column label="基肥用量(斤/穴)" align="center" prop="baseFertilizerAmount" />
        <el-table-column label="回填土方式" align="center" prop="backfillSoil" />
        <el-table-column label="实际面积(亩)" align="center" prop="actualArea" />
        <el-table-column label="作业人员" align="center" prop="operatorName" />
        <el-table-column label="联系电话" align="center" prop="operatorPhone" />
        <el-table-column label="监管人员" align="center" prop="supervisorName" />
        <el-table-column label="现场照片" align="center" prop="preparationImages" width="100">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-picture-outline" @click="handleViewImages(scope.row.preparationImages)">查看</el-button>
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestSitePreparation:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestSitePreparation:remove']">删除</el-button>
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
            <el-form-item label="穴规格" prop="holeSpec">
              <el-input v-model="form.holeSpec" placeholder="请输入穴规格" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="穴密度(穴/亩)" prop="holeDensity">
              <el-input-number v-model="form.holeDensity" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="总穴数" prop="totalHoles">
              <el-input-number v-model="form.totalHoles" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="回填土方式" prop="backfillSoil">
              <el-input v-model="form.backfillSoil" placeholder="请输入回填土方式" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="开始日期" prop="startDate">
              <el-date-picker v-model="form.startDate" type="date" value-format="yyyy-MM-dd" placeholder="选择开始日期" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束日期" prop="endDate">
              <el-date-picker v-model="form.endDate" type="date" value-format="yyyy-MM-dd" placeholder="选择结束日期" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="基肥类型" prop="baseFertilizerType">
              <el-input v-model="form.baseFertilizerType" placeholder="请输入基肥类型" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="基肥用量(斤/穴)" prop="baseFertilizerAmount">
              <el-input-number v-model="form.baseFertilizerAmount" :min="0" :precision="2" style="width: 100%" />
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
            <el-form-item label="现场照片" prop="preparationImages">
              <image-upload v-model="form.preparationImages" :limit="5" />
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

    <el-dialog title="整地照片" :visible.sync="imageDialogVisible" width="800px" append-to-body>
      <div class="image-preview-container">
        <div v-for="(img, index) in previewImages" :key="index" class="image-item">
          <el-image :src="baseUrl + img" :preview-src-list="[baseUrl + img]" fit="cover" class="image-thumb" />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listForestSitePreparation, getForestSitePreparation, delForestSitePreparation, addForestSitePreparation, updateForestSitePreparation } from "@/api/agriculture/forestSitePreparation";
import { listLand } from "@/api/agriculture/land";
import ImageUpload from "@/components/ImageUpload";

export default {
  name: "ForestSitePreparation",
  components: { ImageUpload },
  data() {
    return {
      baseUrl: process.env.VUE_APP_BASE_API,
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      preparationList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        startDate: [{ required: true, message: "开始日期不能为空", trigger: "change" }],
        endDate: [{ required: true, message: "结束日期不能为空", trigger: "change" }]
      },
      imageDialogVisible: false, previewImages: []
    };
  },
  created() { this.getList(); this.getLandList(); },
  methods: {
    getLandList() { listLand({ pageNum: 1, pageSize: 1000 }).then(response => { this.landOptions = response.rows; }); },
    getList() {
      this.loading = true;
      listForestSitePreparation(this.queryParams).then(response => { this.preparationList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { preparationId: null, landId: null, landName: null, holeSpec: null, holeDensity: null, totalHoles: null, startDate: null, endDate: null, baseFertilizerType: null, baseFertilizerAmount: null, backfillSoil: null, operatorName: null, operatorPhone: null, supervisorName: null, preparationImages: null, actualArea: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.preparationId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加林地整地信息"; },
    handleUpdate(row) {
      this.reset();
      const preparationId = row.preparationId || this.ids;
      getForestSitePreparation(preparationId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改林地整地信息"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.preparationId != null) { updateForestSitePreparation(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestSitePreparation(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const preparationIds = row.preparationId || this.ids;
      this.$modal.confirm('是否确认删除林地整地信息编号为"' + preparationIds + '"的数据项？').then(() => { return delForestSitePreparation(preparationIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestSitePreparation/export', { ...this.queryParams }, `forestSitePreparation_${new Date().getTime()}.xlsx`);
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