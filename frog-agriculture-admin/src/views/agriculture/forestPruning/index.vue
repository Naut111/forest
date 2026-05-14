<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="修剪类型" prop="pruningType">
          <el-select v-model="queryParams.pruningType" placeholder="请选择修剪类型" clearable>
            <el-option label="整形修剪" value="整形修剪" />
            <el-option label="修枝" value="修枝" />
            <el-option label="间伐" value="间伐" />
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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestPruning:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestPruning:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestPruning:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestPruning:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="pruningList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="修剪ID" align="center" prop="pruningId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="修枝类型" align="center" prop="pruningType">
          <template slot-scope="scope">
            <el-tag size="small" :type="getTypeTag(scope.row.pruningType)">{{ scope.row.pruningType }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="修枝高度(m)" align="center" prop="pruningHeight" />
        <el-table-column label="作业时间" align="center" width="180">
          <template slot-scope="scope">
            <span>{{ scope.row.startDate }} 至 {{ scope.row.endDate }}</span>
          </template>
        </el-table-column>
        <el-table-column label="使用工具" align="center" prop="toolType" />
        <el-table-column label="实际面积(亩)" align="center" prop="actualArea" />
        <el-table-column label="作业人员" align="center" prop="operatorName" />
        <el-table-column label="联系电话" align="center" prop="operatorPhone" />
        <el-table-column label="监管人员" align="center" prop="supervisorName" />
        <el-table-column label="现场照片" align="center" prop="pruningImages" width="100">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-picture-outline" @click="handleViewImages(scope.row.pruningImages)">查看</el-button>
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestPruning:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestPruning:remove']">删除</el-button>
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
            <el-form-item label="修枝类型" prop="pruningType">
              <el-select v-model="form.pruningType" placeholder="请选择修枝类型" style="width: 100%">
                <el-option label="整形修剪" value="整形修剪" />
                <el-option label="修枝" value="修枝" />
                <el-option label="间伐" value="间伐" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="修枝高度(m)" prop="pruningHeight">
              <el-input-number v-model="form.pruningHeight" :min="0" :precision="1" style="width: 100%" />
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
            <el-form-item label="使用工具" prop="toolType">
              <el-input v-model="form.toolType" placeholder="请输入使用工具" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="实际面积(亩)" prop="actualArea">
              <el-input-number v-model="form.actualArea" :min="0" :precision="2" style="width: 100%" />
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
        </el-row>
        <el-row>
          <el-col :span="24">
            <el-form-item label="现场照片" prop="pruningImages">
              <image-upload v-model="form.pruningImages" :limit="5" />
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
import { listForestPruning, getForestPruning, delForestPruning, addForestPruning, updateForestPruning } from "@/api/agriculture/forestPruning";
import { listLand } from "@/api/agriculture/land";
import ImageUpload from "@/components/ImageUpload";

export default {
  name: "ForestPruning",
  components: { ImageUpload },
  data() {
    return {
      baseUrl: process.env.VUE_APP_BASE_API,
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      pruningList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null, pruningType: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        pruningType: [{ required: true, message: "修枝类型不能为空", trigger: "change" }],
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
      listForestPruning(this.queryParams).then(response => { this.pruningList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { pruningId: null, landId: null, landName: null, pruningType: null, pruningHeight: null, startDate: null, endDate: null, toolType: null, operatorName: null, operatorPhone: null, supervisorName: null, pruningImages: null, actualArea: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.pruningId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加修剪信息"; },
    handleUpdate(row) {
      this.reset();
      const pruningId = row.pruningId || this.ids;
      getForestPruning(pruningId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改修剪信息"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.pruningId != null) { updateForestPruning(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestPruning(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const pruningIds = row.pruningId || this.ids;
      this.$modal.confirm('是否确认删除修剪信息编号为"' + pruningIds + '"的数据项？').then(() => { return delForestPruning(pruningIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestPruning/export', { ...this.queryParams }, `forestPruning_${new Date().getTime()}.xlsx`);
      }).catch(() => {});
    },
    handleViewImages(images) { if (!images) { this.$message.warning('暂无图片'); return; } this.previewImages = images.split(','); this.imageDialogVisible = true; },
    getTypeTag(type) { const tagMap = { '整形修剪': 'success', '修枝': 'warning', '间伐': 'danger' }; return tagMap[type] || ''; }
  }
};
</script>

<style lang="scss" scoped>
.image-preview-container { display: flex; flex-wrap: wrap; gap: 10px; }
.image-preview-container .image-item { width: 200px; height: 200px; }
.image-preview-container .image-item .image-thumb { width: 100%; height: 100%; border-radius: 4px; }
</style>