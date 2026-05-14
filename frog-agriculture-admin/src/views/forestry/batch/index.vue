<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" :inline="true" v-show="showSearch" label-width="68px">
      <el-form-item label="批次名称" prop="batchName">
        <el-input
          v-model="queryParams.batchName"
          placeholder="请输入批次名称"
          clearable
          size="small"
          @keyup.enter.native="handleQuery"
        />
      </el-form-item>
      <el-form-item label="状态" prop="status">
        <el-select v-model="queryParams.status" placeholder="状态" clearable size="small">
          <el-option
            v-for="item in statusOptions"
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
          v-hasPermi="['forestry:batch:add']"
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
          v-hasPermi="['forestry:batch:edit']"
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
          v-hasPermi="['forestry:batch:remove']"
        >删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="warning"
          plain
          icon="el-icon-download"
          size="mini"
          @click="handleExport"
          v-hasPermi="['forestry:batch:export']"
        >导出</el-button>
      </el-col>
      <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="batchList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
      <el-table-column label="批次名称" align="center" prop="batchName" />
      <el-table-column label="林地" align="center" prop="landName" />
      <el-table-column label="树种" align="center" prop="speciesName" />
      <el-table-column label="造林面积" align="center" prop="plantArea" />
      <el-table-column label="株密度" align="center" prop="density" />
      <el-table-column label="造林时间" align="center" prop="plantTime" width="180">
        <template slot-scope="scope">
          <span>{{ parseTime(scope.row.plantTime) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="状态" align="center" prop="status">
        <template slot-scope="scope">
          <el-tag :type="statusTagType(scope.row.status)">{{ formatStatus(scope.row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width">
        <template slot-scope="scope">
          <el-button
            size="mini"
            type="text"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['forestry:batch:edit']"
          >修改</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['forestry:batch:remove']"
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

    <!-- 添加或修改造林批次对话框 -->
    <el-dialog :title="title" :visible.sync="open" width="600px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="批次名称" prop="batchName">
          <el-input v-model="form.batchName" placeholder="请输入批次名称" />
        </el-form-item>
        <el-form-item label="林地" prop="landId">
          <el-input v-model="form.landId" placeholder="请输入林地ID" />
        </el-form-item>
        <el-form-item label="树种" prop="speciesId">
          <el-input v-model="form.speciesId" placeholder="请输入树种ID" />
        </el-form-item>
        <el-form-item label="造林面积" prop="plantArea">
          <el-input v-model="form.plantArea" placeholder="请输入造林面积" />
        </el-form-item>
        <el-form-item label="株密度" prop="density">
          <el-input v-model="form.density" placeholder="请输入株密度" />
        </el-form-item>
        <el-form-item label="造林时间" prop="plantTime">
          <el-date-picker clearable size="small"
            v-model="form.plantTime"
            type="date"
            value-format="yyyy-MM-dd"
            placeholder="选择造林时间">
          </el-date-picker>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择状态">
            <el-option
              v-for="item in statusOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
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
import { listPlantBatch, getPlantBatch, delPlantBatch, addPlantBatch, updatePlantBatch } from "@/api/forestry/batch";

export default {
  name: "PlantBatch",
  data() {
    return {
      loading: true,
      ids: [],
      single: true,
      multiple: true,
      showSearch: true,
      total: 0,
      batchList: [],
      title: "",
      open: false,
      statusOptions: [
        { value: '0', label: '进行中' },
        { value: '1', label: '已完成' },
        { value: '2', label: '已终止' }
      ],
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        batchName: undefined,
        status: undefined
      },
      form: {},
      rules: {
        batchName: [
          { required: true, message: "批次名称不能为空", trigger: "blur" }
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
      listPlantBatch(this.queryParams).then(response => {
        this.batchList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    formatStatus(value) {
      const item = this.statusOptions.find(opt => opt.value === value);
      return item ? item.label : value;
    },
    statusTagType(value) {
      const map = { '0': '', '1': 'success', '2': 'danger' };
      return map[value] || '';
    },
    cancel() {
      this.open = false;
      this.reset();
    },
    reset() {
      this.form = {
        batchId: undefined,
        batchName: undefined,
        landId: undefined,
        speciesId: undefined,
        plantArea: undefined,
        density: undefined,
        plantTime: undefined,
        status: "0",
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
      this.ids = selection.map(item => item.batchId);
      this.single = selection.length != 1;
      this.multiple = !selection.length;
    },
    handleAdd() {
      this.reset();
      this.open = true;
      this.title = "添加造林批次";
    },
    handleUpdate(row) {
      this.reset();
      const batchId = row.batchId || this.ids;
      getPlantBatch(batchId).then(response => {
        this.form = response.data;
        this.open = true;
        this.title = "修改造林批次";
      });
    },
    submitForm: function() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.batchId != undefined) {
            updatePlantBatch(this.form).then(response => {
              this.$modal.msgSuccess("修改成功");
              this.open = false;
              this.getList();
            });
          } else {
            addPlantBatch(this.form).then(response => {
              this.$modal.msgSuccess("新增成功");
              this.open = false;
              this.getList();
            });
          }
        }
      });
    },
    handleDelete(row) {
      const batchIds = row.batchId || this.ids;
      this.$modal.confirm('是否确认删除造林批次编号为"' + batchIds + '"的数据项？').then(function() {
        return delPlantBatch(batchIds);
      }).then(() => {
        this.getList();
        this.$modal.msgSuccess("删除成功");
      }).catch(() => {});
    },
    handleExport() {
      this.download('forestry/batch/export', {
        ...this.queryParams
      }, `plant_batch_${new Date().getTime()}.xlsx`);
    }
  }
};
</script>
