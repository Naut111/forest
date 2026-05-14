<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" :inline="true" v-show="showSearch" label-width="68px">
      <el-form-item label="品种名称" prop="breedName">
        <el-input
          v-model="queryParams.breedName"
          placeholder="请输入品种名称"
          clearable
          size="small"
          @keyup.enter.native="handleQuery"
        />
      </el-form-item>
      <el-form-item label="动物类型" prop="animalType">
        <el-select v-model="queryParams.animalType" placeholder="动物类型" clearable size="small">
          <el-option
            v-for="item in animalTypeOptions"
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
          v-hasPermi="['livestock:breed:add']"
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
          v-hasPermi="['livestock:breed:edit']"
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
          v-hasPermi="['livestock:breed:remove']"
        >删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="warning"
          plain
          icon="el-icon-download"
          size="mini"
          @click="handleExport"
          v-hasPermi="['livestock:breed:export']"
        >导出</el-button>
      </el-col>
      <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="breedList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
      <el-table-column label="品种名称" align="center" prop="breedName" />
      <el-table-column label="动物类型" align="center" prop="animalType">
        <template slot-scope="scope">
          <el-tag :type="animalTypeTagType(scope.row.animalType)">{{ formatAnimalType(scope.row.animalType) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="品种来源" align="center" prop="breedOrigin" />
      <el-table-column label="生长周期(天)" align="center" prop="growthCycle" />
      <el-table-column label="出栏均重(kg)" align="center" prop="avgWeight" />
      <el-table-column label="料肉比" align="center" prop="feedRatio" />
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width">
        <template slot-scope="scope">
          <el-button
            size="mini"
            type="text"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['livestock:breed:edit']"
          >修改</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['livestock:breed:remove']"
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

    <!-- 添加或修改品种对话框 -->
    <el-dialog :title="title" :visible.sync="open" width="600px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="120px">
        <el-form-item label="品种名称" prop="breedName">
          <el-input v-model="form.breedName" placeholder="请输入品种名称" />
        </el-form-item>
        <el-form-item label="动物类型" prop="animalType">
          <el-select v-model="form.animalType" placeholder="请选择动物类型">
            <el-option
              v-for="item in animalTypeOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="品种来源" prop="breedOrigin">
          <el-input v-model="form.breedOrigin" placeholder="请输入品种来源" />
        </el-form-item>
        <el-form-item label="生长周期(天)" prop="growthCycle">
          <el-input v-model="form.growthCycle" placeholder="请输入生长周期" />
        </el-form-item>
        <el-form-item label="出栏均重(kg)" prop="avgWeight">
          <el-input v-model="form.avgWeight" placeholder="请输入出栏均重" />
        </el-form-item>
        <el-form-item label="料肉比" prop="feedRatio">
          <el-input v-model="form.feedRatio" placeholder="请输入料肉比" />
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
import { listBreed, getBreed, delBreed, addBreed, updateBreed } from "@/api/livestock/breed";

export default {
  name: "Breed",
  data() {
    return {
      loading: true,
      ids: [],
      single: true,
      multiple: true,
      showSearch: true,
      total: 0,
      breedList: [],
      title: "",
      open: false,
      animalTypeOptions: [
        { value: 'cattle', label: '牛' },
        { value: 'pig', label: '猪' },
        { value: 'sheep', label: '羊' },
        { value: 'poultry', label: '禽类' },
        { value: 'aquatic', label: '水产' }
      ],
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        breedName: undefined,
        animalType: undefined
      },
      form: {},
      rules: {
        breedName: [
          { required: true, message: "品种名称不能为空", trigger: "blur" }
        ],
        animalType: [
          { required: true, message: "动物类型不能为空", trigger: "change" }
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
      listBreed(this.queryParams).then(response => {
        this.breedList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    formatAnimalType(value) {
      const item = this.animalTypeOptions.find(opt => opt.value === value);
      return item ? item.label : value;
    },
    animalTypeTagType(value) {
      const map = { cattle: '', pig: 'success', sheep: 'warning', poultry: 'info', aquatic: 'danger' };
      return map[value] || '';
    },
    cancel() {
      this.open = false;
      this.reset();
    },
    reset() {
      this.form = {
        breedId: undefined,
        breedName: undefined,
        animalType: undefined,
        breedOrigin: undefined,
        growthCycle: undefined,
        avgWeight: undefined,
        feedRatio: undefined,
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
      this.ids = selection.map(item => item.breedId);
      this.single = selection.length != 1;
      this.multiple = !selection.length;
    },
    handleAdd() {
      this.reset();
      this.open = true;
      this.title = "添加品种";
    },
    handleUpdate(row) {
      this.reset();
      const breedId = row.breedId || this.ids;
      getBreed(breedId).then(response => {
        this.form = response.data;
        this.open = true;
        this.title = "修改品种";
      });
    },
    submitForm: function() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.breedId != undefined) {
            updateBreed(this.form).then(response => {
              this.$modal.msgSuccess("修改成功");
              this.open = false;
              this.getList();
            });
          } else {
            addBreed(this.form).then(response => {
              this.$modal.msgSuccess("新增成功");
              this.open = false;
              this.getList();
            });
          }
        }
      });
    },
    handleDelete(row) {
      const breedIds = row.breedId || this.ids;
      this.$modal.confirm('是否确认删除品种编号为"' + breedIds + '"的数据项？').then(function() {
        return delBreed(breedIds);
      }).then(() => {
        this.getList();
        this.$modal.msgSuccess("删除成功");
      }).catch(() => {});
    },
    handleExport() {
      this.download('livestock/breed/export', {
        ...this.queryParams
      }, `breed_${new Date().getTime()}.xlsx`);
    }
  }
};
</script>
