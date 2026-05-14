<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="采伐类型" prop="harvestType">
          <el-select v-model="queryParams.harvestType" placeholder="请选择采伐类型" clearable>
            <el-option label="主伐" value="主伐" />
            <el-option label="间伐" value="间伐" />
            <el-option label="更新采伐" value="更新采伐" />
            <el-option label="卫生伐" value="卫生伐" />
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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestHarvestRecord:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestHarvestRecord:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestHarvestRecord:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestHarvestRecord:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="harvestList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="采伐ID" align="center" prop="harvestId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="采伐类型" align="center" prop="harvestType">
          <template slot-scope="scope">
            <el-tag size="small" :type="getTypeTag(scope.row.harvestType)">{{ scope.row.harvestType }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="采伐方式" align="center" prop="harvestMethod" />
        <el-table-column label="采伐面积(亩)" align="center" prop="harvestArea" />
        <el-table-column label="作业时间" align="center" width="180">
          <template slot-scope="scope">
            <span>{{ scope.row.harvestStartDate }} 至 {{ scope.row.harvestEndDate }}</span>
          </template>
        </el-table-column>
        <el-table-column label="采伐株数" align="center" prop="harvestedTrees" />
        <el-table-column label="采伐蓄积(m³)" align="center" prop="totalVolume" />
        <el-table-column label="出材量(m³)" align="center" prop="timberOutput" />
        <el-table-column label="出材率(%)" align="center" prop="outputRate" />
        <el-table-column label="作业人员" align="center" prop="operatorName" />
        <el-table-column label="现场照片" align="center" prop="harvestImages" width="100">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-picture-outline" @click="handleViewImages(scope.row.harvestImages)">查看</el-button>
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestHarvestRecord:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestHarvestRecord:remove']">删除</el-button>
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
            <el-form-item label="采伐类型" prop="harvestType">
              <el-select v-model="form.harvestType" placeholder="请选择采伐类型" style="width: 100%">
                <el-option label="主伐" value="主伐" />
                <el-option label="间伐" value="间伐" />
                <el-option label="更新采伐" value="更新采伐" />
                <el-option label="卫生伐" value="卫生伐" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="采伐方式" prop="harvestMethod">
              <el-input v-model="form.harvestMethod" placeholder="请输入采伐方式" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="采伐面积(亩)" prop="harvestArea">
              <el-input-number v-model="form.harvestArea" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="采伐株数" prop="harvestedTrees">
              <el-input-number v-model="form.harvestedTrees" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="采伐开始日期" prop="harvestStartDate">
              <el-date-picker v-model="form.harvestStartDate" type="date" value-format="yyyy-MM-dd" placeholder="选择开始日期" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="采伐结束日期" prop="harvestEndDate">
              <el-date-picker v-model="form.harvestEndDate" type="date" value-format="yyyy-MM-dd" placeholder="选择结束日期" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="采伐蓄积(m³)" prop="totalVolume">
              <el-input-number v-model="form.totalVolume" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="出材量(m³)" prop="timberOutput">
              <el-input-number v-model="form.timberOutput" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="出材率(%)" prop="outputRate">
              <el-input-number v-model="form.outputRate" :min="0" :max="100" :precision="1" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="采伐剩余物处理" prop="residueTreatment">
              <el-input v-model="form.residueTreatment" placeholder="请输入处理方式" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="作业人员" prop="operatorName">
              <el-input v-model="form.operatorName" placeholder="请输入作业人员" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="联系电话" prop="operatorPhone">
              <el-input v-model="form.operatorPhone" placeholder="请输入联系电话" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="监管人员" prop="supervisorName">
              <el-input v-model="form.supervisorName" placeholder="请输入监管人员" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="现场照片" prop="harvestImages">
              <image-upload v-model="form.harvestImages" :limit="5" />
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
import { listForestHarvestRecord, getForestHarvestRecord, delForestHarvestRecord, addForestHarvestRecord, updateForestHarvestRecord } from "@/api/agriculture/forestHarvestRecord";
import { listLand } from "@/api/agriculture/land";
import ImageUpload from "@/components/ImageUpload";

export default {
  name: "ForestHarvestRecord",
  components: { ImageUpload },
  data() {
    return {
      baseUrl: process.env.VUE_APP_BASE_API,
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      harvestList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null, harvestType: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        harvestType: [{ required: true, message: "采伐类型不能为空", trigger: "change" }],
        harvestStartDate: [{ required: true, message: "采伐开始日期不能为空", trigger: "change" }]
      },
      imageDialogVisible: false, previewImages: []
    };
  },
  created() { this.getList(); this.getLandList(); },
  methods: {
    getLandList() { listLand({ pageNum: 1, pageSize: 1000 }).then(response => { this.landOptions = response.rows; }); },
    getList() {
      this.loading = true;
      listForestHarvestRecord(this.queryParams).then(response => { this.harvestList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { harvestId: null, landId: null, landName: null, harvestType: null, harvestMethod: null, harvestArea: null, harvestStartDate: null, harvestEndDate: null, harvestedTrees: null, totalVolume: null, timberOutput: null, outputRate: null, residueTreatment: null, operatorName: null, operatorPhone: null, supervisorName: null, harvestImages: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.harvestId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加采伐记录"; },
    handleUpdate(row) {
      this.reset();
      const harvestId = row.harvestId || this.ids;
      getForestHarvestRecord(harvestId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改采伐记录"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.harvestId != null) { updateForestHarvestRecord(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestHarvestRecord(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const harvestIds = row.harvestId || this.ids;
      this.$modal.confirm('是否确认删除采伐记录编号为"' + harvestIds + '"的数据项？').then(() => { return delForestHarvestRecord(harvestIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestHarvestRecord/export', { ...this.queryParams }, `forestHarvestRecord_${new Date().getTime()}.xlsx`);
      }).catch(() => {});
    },
    handleViewImages(images) { if (!images) { this.$message.warning('暂无图片'); return; } this.previewImages = images.split(','); this.imageDialogVisible = true; },
    getTypeTag(type) { const tagMap = { '主伐': 'danger', '间伐': 'warning', '更新采伐': 'success', '卫生伐': 'info' }; return tagMap[type] || ''; }
  }
};
</script>

<style lang="scss" scoped>
.image-preview-container { display: flex; flex-wrap: wrap; gap: 10px; }
.image-preview-container .image-item { width: 200px; height: 200px; }
.image-preview-container .image-item .image-thumb { width: 100%; height: 100%; border-radius: 4px; }
</style>