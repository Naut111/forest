<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" :inline="true" v-show="showSearch" label-width="68px">
      <el-form-item label="树种名称" prop="speciesName">
        <el-input
          v-model="queryParams.speciesName"
          placeholder="请输入树种名称"
          clearable
          size="small"
          @keyup.enter.native="handleQuery"
        />
      </el-form-item>
      <el-form-item label="类型" prop="speciesType">
        <el-select v-model="queryParams.speciesType" placeholder="类型" clearable size="small">
          <el-option
            v-for="item in typeOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="el-icon-search" size="mini" @click="handleQuery">搜索</el-button>
        <el-button icon="el-icon-refresh" size="mini" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button
          type="primary"
          plain
          icon="el-icon-plus"
          size="mini"
          @click="handleAdd"
          v-hasPermi="['forestry:species:add']"
        >新增</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="success"
          plain
          icon="el-icon-edit"
          size="mini"
          :disabled="single"
          @click="handleUpdate"
          v-hasPermi="['forestry:species:edit']"
        >修改</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="danger"
          plain
          icon="el-icon-delete"
          size="mini"
          :disabled="multiple"
          @click="handleDelete"
          v-hasPermi="['forestry:species:remove']"
        >删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="warning"
          plain
          icon="el-icon-download"
          size="mini"
          @click="handleExport"
          v-hasPermi="['forestry:species:export']"
        >导出</el-button>
      </el-col>
      <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="speciesList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
      <el-table-column label="树种名称" align="center" prop="speciesName" />
      <el-table-column label="拉丁学名" align="center" prop="latinName" />
      <el-table-column label="类型" align="center" prop="speciesType">
        <template slot-scope="scope">
          <el-tag :type="typeTagType(scope.row.speciesType)">{{ formatType(scope.row.speciesType) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="生长周期(年)" align="center" prop="growthCycle" />
      <el-table-column label="适宜区域" align="center" prop="suitableArea" />
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width">
        <template slot-scope="scope">
          <el-button
            size="mini"
            type="text"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['forestry:species:edit']"
          >修改</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['forestry:species:remove']"
          >删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <pagination
      v-show="total>0"
      :total="total"
      :page.sync="queryParams.pageNum"
      :limit.sync="queryParams.pageSize"
      @pagination="getList"
    />

    <!-- 添加或修改树种对话框 -->
    <el-dialog :title="title" :visible.sync="open" width="600px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="树种名称" prop="speciesName">
          <el-input v-model="form.speciesName" placeholder="请输入树种名称" />
        </el-form-item>
        <el-form-item label="拉丁学名" prop="latinName">
          <el-input v-model="form.latinName" placeholder="请输入拉丁学名" />
        </el-form-item>
        <el-form-item label="类型" prop="speciesType">
          <el-select v-model="form.speciesType" placeholder="请选择类型">
            <el-option
              v-for="item in typeOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="生长周期(年)" prop="growthCycle">
          <el-input v-model="form.growthCycle" placeholder="请输入生长周期" />
        </el-form-item>
        <el-form-item label="适宜区域" prop="suitableArea">
          <el-input v-model="form.suitableArea" placeholder="请输入适宜区域" />
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="form.remark" type="textarea" placeholder="请输入内容" />
        </el-form-item>
      </el-form>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="submitForm">确 定</el-button>
        <el-button @click="cancel">取 消</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listTreeSpecies, getTreeSpecies, delTreeSpecies, addTreeSpecies, updateTreeSpecies } from "@/api/forestry/species";

export default {
  name: "TreeSpecies",
  data() {
    return {
      loading: true,
      ids: [],
      single: true,
      multiple: true,
      showSearch: true,
      total: 0,
      speciesList: [],
      title: "",
      open: false,
      typeOptions: [
        { value: 'timber', label: '用材林' },
        { value: 'economic', label: '经济林' },
        { value: 'ornamental', label: '观赏林' },
        { value: 'protection', label: '防护林' }
      ],
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        speciesName: undefined,
        speciesType: undefined
      },
      form: {},
      rules: {
        speciesName: [
          { required: true, message: "树种名称不能为空", trigger: "blur" }
        ]
      }
    };
  },
  created() {
    this.getList();
  },
  methods: {
    getList() {
      this.loading = true;
      listTreeSpecies(this.queryParams).then(response => {
        this.speciesList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    formatType(value) {
      const item = this.typeOptions.find(opt => opt.value === value);
      return item ? item.label : value;
    },
    typeTagType(value) {
      const map = { timber: '', economic: 'success', ornamental: 'warning', protection: 'info' };
      return map[value] || '';
    },
    cancel() {
      this.open = false;
      this.reset();
    },
    reset() {
      this.form = {
        speciesId: undefined,
        speciesName: undefined,
        latinName: undefined,
        speciesType: undefined,
        growthCycle: undefined,
        suitableArea: undefined,
        remark: undefined
      };
      this.resetForm("form");
    },
    handleQuery() {
      this.queryParams.pageNum = 1;
      this.getList();
    },
    resetQuery() {
      this.resetForm("queryForm");
      this.handleQuery();
    },
    handleSelectionChange(selection) {
      this.ids = selection.map(item => item.speciesId);
      this.single = selection.length != 1;
      this.multiple = !selection.length;
    },
    handleAdd() {
      this.reset();
      this.open = true;
      this.title = "添加树种";
    },
    handleUpdate(row) {
      this.reset();
      const speciesId = row.speciesId || this.ids;
      getTreeSpecies(speciesId).then(response => {
        this.form = response.data;
        this.open = true;
        this.title = "修改树种";
      });
    },
    submitForm: function() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.speciesId != undefined) {
            updateTreeSpecies(this.form).then(response => {
              this.$modal.msgSuccess("修改成功");
              this.open = false;
              this.getList();
            });
          } else {
            addTreeSpecies(this.form).then(response => {
              this.$modal.msgSuccess("新增成功");
              this.open = false;
              this.getList();
            });
          }
        }
      });
    },
    handleDelete(row) {
      const speciesIds = row.speciesId || this.ids;
      this.$modal.confirm('是否确认删除树种编号为"' + speciesIds + '"的数据项？').then(function() {
        return delTreeSpecies(speciesIds);
      }).then(() => {
        this.getList();
        this.$modal.msgSuccess("删除成功");
      }).catch(() => {});
    },
    handleExport() {
      this.download('forestry/species/export', {
        ...this.queryParams
      }, `tree_species_${new Date().getTime()}.xlsx`);
    }
  }
};
</script>
