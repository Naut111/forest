<template>
  <div class="app-container">
    <el-card v-show="showSearch" class="card-margin-bottom">
      <el-form :model="queryParams" ref="queryForm" size="small" :inline="true" v-show="showSearch" label-width="68px" class="form-minus-bottom">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="queryParams.landName" placeholder="请输入林地名称" clearable @keyup.enter.native="handleQuery" />
        </el-form-item>
        <el-form-item label="病虫害类型" prop="pestType">
          <el-input v-model="queryParams.pestType" placeholder="请输入病虫害类型" clearable @keyup.enter.native="handleQuery" />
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
          <el-button type="primary" plain icon="el-icon-plus" size="mini" @click="handleAdd" v-hasPermi="['agriculture:forestPestControl:add']">新增</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="success" plain icon="el-icon-edit" size="mini" :disabled="single" @click="handleUpdate" v-hasPermi="['agriculture:forestPestControl:edit']">修改</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="danger" plain icon="el-icon-delete" size="mini" :disabled="multiple" @click="handleDelete" v-hasPermi="['agriculture:forestPestControl:remove']">删除</el-button>
        </el-col>
        <el-col :span="1.5">
          <el-button type="warning" plain icon="el-icon-download" size="mini" @click="handleExport" v-hasPermi="['agriculture:forestPestControl:export']">导出</el-button>
        </el-col>
        <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
      </el-row>

      <el-table v-loading="loading" :data="controlList" @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="防治ID" align="center" prop="controlId" />
        <el-table-column label="林地名称" align="center" prop="landName" />
        <el-table-column label="病虫害类型" align="center" prop="pestType" />
        <el-table-column label="病虫害名称" align="center" prop="pestName" />
        <el-table-column label="危害程度" align="center" prop="damageLevel">
          <template slot-scope="scope">
            <el-tag size="small" :type="getLevelTag(scope.row.damageLevel)">{{ scope.row.damageLevel }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="受害面积(亩)" align="center" prop="damageArea" />
        <el-table-column label="防治方式" align="center" prop="controlMethod" />
        <el-table-column label="第几次防治" align="center" prop="controlTimes" />
        <el-table-column label="作业时间" align="center" width="180">
          <template slot-scope="scope">
            <span>{{ scope.row.operationDateStart }} 至 {{ scope.row.operationDateEnd }}</span>
          </template>
        </el-table-column>
        <el-table-column label="药剂名称" align="center" prop="pesticideName" />
        <el-table-column label="药剂用量" align="center" prop="pesticideAmount" />
        <el-table-column label="喷施工具" align="center" prop="sprayTool" />
        <el-table-column label="用水量(斤/公顷)" align="center" prop="waterAmount" />
        <el-table-column label="实际防治面积(亩)" align="center" prop="actualArea" />
        <el-table-column label="作业人员" align="center" prop="operatorName" />
        <el-table-column label="联系电话" align="center" prop="operatorPhone" />
        <el-table-column label="监管人员" align="center" prop="supervisorName" />
        <el-table-column label="现场照片" align="center" prop="controlImages" width="100">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-picture-outline" @click="handleViewImages(scope.row.controlImages)">查看</el-button>
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" class-name="small-padding fixed-width" width="180">
          <template slot-scope="scope">
            <el-button size="mini" type="text" icon="el-icon-edit" @click="handleUpdate(scope.row)" v-hasPermi="['agriculture:forestPestControl:edit']">修改</el-button>
            <el-button size="mini" type="text" icon="el-icon-delete" @click="handleDelete(scope.row)" v-hasPermi="['agriculture:forestPestControl:remove']">删除</el-button>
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
            <el-form-item label="病虫害类型" prop="pestType">
              <el-input v-model="form.pestType" placeholder="如：松材线虫病、松毛虫" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="病虫害名称" prop="pestName">
              <el-input v-model="form.pestName" placeholder="请输入病虫害名称" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="危害程度" prop="damageLevel">
              <el-select v-model="form.damageLevel" placeholder="请选择危害程度" style="width: 100%">
                <el-option label="轻度" value="轻度" />
                <el-option label="中度" value="中度" />
                <el-option label="重度" value="重度" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="受害面积(亩)" prop="damageArea">
              <el-input-number v-model="form.damageArea" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="防治方式" prop="controlMethod">
              <el-select v-model="form.controlMethod" placeholder="请选择防治方式" style="width: 100%">
                <el-option label="生物防治" value="生物防治" />
                <el-option label="化学防治" value="化学防治" />
                <el-option label="物理防治" value="物理防治" />
                <el-option label="综合防治" value="综合防治" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="第几次防治" prop="controlTimes">
              <el-input-number v-model="form.controlTimes" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="开始日期" prop="operationDateStart">
              <el-date-picker v-model="form.operationDateStart" type="date" value-format="yyyy-MM-dd" placeholder="选择开始日期" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束日期" prop="operationDateEnd">
              <el-date-picker v-model="form.operationDateEnd" type="date" value-format="yyyy-MM-dd" placeholder="选择结束日期" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="药剂名称" prop="pesticideName">
              <el-input v-model="form.pesticideName" placeholder="请输入药剂名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="药剂用量" prop="pesticideAmount">
              <el-input-number v-model="form.pesticideAmount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="是否二次稀释" prop="isDilution">
              <el-select v-model="form.isDilution" placeholder="请选择" style="width: 100%">
                <el-option label="是" value="是" />
                <el-option label="否" value="否" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="喷施工具" prop="sprayTool">
              <el-input v-model="form.sprayTool" placeholder="请输入喷施工具" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="用水量(斤/公顷)" prop="waterAmount">
              <el-input-number v-model="form.waterAmount" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="实际防治面积(亩)" prop="actualArea">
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
            <el-form-item label="现场照片" prop="controlImages">
              <image-upload v-model="form.controlImages" :limit="5" />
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
import { listForestPestControl, getForestPestControl, delForestPestControl, addForestPestControl, updateForestPestControl } from "@/api/agriculture/forestPestControl";
import { listLand } from "@/api/agriculture/land";
import ImageUpload from "@/components/ImageUpload";

export default {
  name: "ForestPestControl",
  components: { ImageUpload },
  data() {
    return {
      baseUrl: process.env.VUE_APP_BASE_API,
      loading: true, ids: [], single: true, multiple: true, showSearch: true, total: 0,
      controlList: [], title: "", open: false, landOptions: [],
      queryParams: { pageNum: 1, pageSize: 10, landName: null, pestType: null },
      form: {},
      rules: {
        landId: [{ required: true, message: "请选择林地", trigger: "change" }],
        pestType: [{ required: true, message: "病虫害类型不能为空", trigger: "blur" }],
        operationDateStart: [{ required: true, message: "开始日期不能为空", trigger: "change" }],
        operationDateEnd: [{ required: true, message: "结束日期不能为空", trigger: "change" }]
      },
      imageDialogVisible: false, previewImages: []
    };
  },
  created() { this.getList(); this.getLandList(); },
  methods: {
    getLandList() { listLand({ pageNum: 1, pageSize: 1000 }).then(response => { this.landOptions = response.rows; }); },
    getList() {
      this.loading = true;
      listForestPestControl(this.queryParams).then(response => { this.controlList = response.rows; this.total = response.total; this.loading = false; });
    },
    cancel() { this.open = false; this.reset(); },
    reset() {
      this.form = { controlId: null, landId: null, landName: null, pestType: null, pestName: null, damageLevel: null, damageArea: null, controlMethod: null, controlTimes: null, operationDateStart: null, operationDateEnd: null, materialId: null, pesticideName: null, pesticideAmount: null, isDilution: null, dilutionImages: null, sprayTool: null, waterAmount: null, operatorName: null, operatorPhone: null, supervisorName: null, controlImages: null, actualArea: null, remark: null };
      this.resetForm("form");
    },
    handleLandChange(landId) { const selectedLand = this.landOptions.find(item => item.landId === landId); if (selectedLand) { this.form.landName = selectedLand.landName; } },
    handleQuery() { this.queryParams.pageNum = 1; this.getList(); },
    resetQuery() { this.resetForm("queryForm"); this.handleQuery(); },
    handleSelectionChange(selection) { this.ids = selection.map(item => item.controlId); this.single = selection.length !== 1; this.multiple = !selection.length; },
    handleAdd() { this.reset(); this.open = true; this.title = "添加病虫害防治信息"; },
    handleUpdate(row) {
      this.reset();
      const controlId = row.controlId || this.ids;
      getForestPestControl(controlId).then(response => { this.form = response.data; if (this.form.landId) { this.form.landId = Number(this.form.landId); } this.open = true; this.title = "修改病虫害防治信息"; });
    },
    submitForm() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.controlId != null) { updateForestPestControl(this.form).then(() => { this.$modal.msgSuccess("修改成功"); this.open = false; this.getList(); }); }
          else { addForestPestControl(this.form).then(() => { this.$modal.msgSuccess("新增成功"); this.open = false; this.getList(); }); }
        }
      });
    },
    handleDelete(row) {
      const controlIds = row.controlId || this.ids;
      this.$modal.confirm('是否确认删除病虫害防治信息编号为"' + controlIds + '"的数据项？').then(() => { return delForestPestControl(controlIds); }).then(() => { this.getList(); this.$modal.msgSuccess("删除成功"); }).catch(() => {});
    },
    handleExport() {
      this.$confirm('是否确认导出所有数据项？', '警告', { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }).then(() => {
        return this.download('agriculture/forestPestControl/export', { ...this.queryParams }, `forestPestControl_${new Date().getTime()}.xlsx`);
      }).catch(() => {});
    },
    handleViewImages(images) { if (!images) { this.$message.warning('暂无图片'); return; } this.previewImages = images.split(','); this.imageDialogVisible = true; },
    getLevelTag(level) { const tagMap = { '轻度': 'success', '中度': 'warning', '重度': 'danger' }; return tagMap[level] || ''; }
  }
};
</script>

<style lang="scss" scoped>
.image-preview-container { display: flex; flex-wrap: wrap; gap: 10px; }
.image-preview-container .image-item { width: 200px; height: 200px; }
.image-preview-container .image-item .image-thumb { width: 100%; height: 100%; border-radius: 4px; }
</style>