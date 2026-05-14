<template>
  <div class="app-container">
    <el-form :model="queryParams" ref="queryForm" :inline="true" v-show="showSearch" label-width="68px">
      <el-form-item label="林地名称" prop="landName">
        <el-input
          v-model="queryParams.landName"
          placeholder="请输入林地名称"
          clearable
          size="small"
          @keyup.enter.native="handleQuery"
        />
      </el-form-item>
      <el-form-item label="林地类型" prop="landType">
        <el-select v-model="queryParams.landType" placeholder="林地类型" clearable size="small">
          <el-option
            v-for="item in landTypeOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="状态" prop="status">
        <el-select v-model="queryParams.status" placeholder="状态" clearable size="small">
          <el-option
            v-for="dict in dict.type.sys_normal_disable"
            :key="dict.value"
            :label="dict.label"
            :value="dict.value"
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
          v-hasPermi="['forestry:land:add']"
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
          v-hasPermi="['forestry:land:edit']"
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
          v-hasPermi="['forestry:land:remove']"
        >删除</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button
          type="warning"
          plain
          icon="el-icon-download"
          size="mini"
          @click="handleExport"
          v-hasPermi="['forestry:land:export']"
        >导出</el-button>
      </el-col>
      <right-toolbar :showSearch.sync="showSearch" @queryTable="getList"></right-toolbar>
    </el-row>

    <el-table v-loading="loading" :data="landList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55" align="center" />
      <el-table-column label="林地名称" align="center" prop="landName" />
      <el-table-column label="类型" align="center" prop="landType">
        <template slot-scope="scope">
          <el-tag :type="landTypeTagType(scope.row.landType)">{{ formatLandType(scope.row.landType) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="面积(亩)" align="center" prop="area" />
      <el-table-column label="主要树种" align="center" prop="mainSpecies" />
      <el-table-column label="海拔" align="center" prop="altitude" />
      <el-table-column label="坡度" align="center" prop="slope" />
      <el-table-column label="状态" align="center" prop="status">
        <template slot-scope="scope">
          <dict-tag :options="dict.type.sys_normal_disable" :value="scope.row.status"/>
        </template>
      </el-table-column>
      <el-table-column label="创建时间" align="center" prop="createTime" width="180">
        <template slot-scope="scope">
          <span>{{ parseTime(scope.row.createTime) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" align="center" class-name="small-padding fixed-width">
        <template slot-scope="scope">
          <el-button
            size="mini"
            type="text"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['forestry:land:edit']"
          >修改</el-button>
          <el-button
            size="mini"
            type="text"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['forestry:land:remove']"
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

    <!-- 添加或修改林地对话框 -->
    <el-dialog :title="title" :visible.sync="open" width="600px" append-to-body>
      <el-form ref="form" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="林地名称" prop="landName">
          <el-input v-model="form.landName" placeholder="请输入林地名称" />
        </el-form-item>
        <el-form-item label="林地类型" prop="landType">
          <el-select v-model="form.landType" placeholder="请选择林地类型">
            <el-option
              v-for="item in landTypeOptions"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="面积(亩)" prop="area">
          <el-input v-model="form.area" placeholder="请输入面积" />
        </el-form-item>
        <el-form-item label="主要树种" prop="mainSpecies">
          <el-input v-model="form.mainSpecies" placeholder="请输入主要树种" />
        </el-form-item>
        <el-form-item label="海拔" prop="altitude">
          <el-input v-model="form.altitude" placeholder="请输入海拔" />
        </el-form-item>
        <el-form-item label="坡度" prop="slope">
          <el-input v-model="form.slope" placeholder="请输入坡度" />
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
import { listForestLand, getForestLand, delForestLand, addForestLand, updateForestLand } from "@/api/forestry/land";

export default {
  name: "ForestLand",
  dicts: ['sys_normal_disable'],
  data() {
    return {
      loading: true,
      ids: [],
      single: true,
      multiple: true,
      showSearch: true,
      total: 0,
      landList: [],
      title: "",
      open: false,
      landTypeOptions: [
        { value: 'natural_forest', label: '天然林' },
        { value: 'plantation', label: '人工林' },
        { value: 'economic_forest', label: '经济林' },
        { value: 'bamboo', label: '竹林' }
      ],
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        landName: undefined,
        landType: undefined,
        status: undefined
      },
      form: {},
      rules: {
        landName: [
          { required: true, message: "林地名称不能为空", trigger: "blur" }
        ],
        landType: [
          { required: true, message: "林地类型不能为空", trigger: "change" }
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
      listForestLand(this.queryParams).then(response => {
        this.landList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    formatLandType(value) {
      const item = this.landTypeOptions.find(opt => opt.value === value);
      return item ? item.label : value;
    },
    landTypeTagType(value) {
      const map = { natural_forest: '', plantation: 'success', economic_forest: 'warning', bamboo: 'info' };
      return map[value] || '';
    },
    cancel() {
      this.open = false;
      this.reset();
    },
    reset() {
      this.form = {
        landId: undefined,
        landName: undefined,
        landType: undefined,
        area: undefined,
        mainSpecies: undefined,
        altitude: undefined,
        slope: undefined,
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
      this.ids = selection.map(item => item.landId);
      this.single = selection.length != 1;
      this.multiple = !selection.length;
    },
    handleAdd() {
      this.reset();
      this.open = true;
      this.title = "添加林地";
    },
    handleUpdate(row) {
      this.reset();
      const landId = row.landId || this.ids;
      getForestLand(landId).then(response => {
        this.form = response.data;
        this.open = true;
        this.title = "修改林地";
      });
    },
    submitForm: function() {
      this.$refs["form"].validate(valid => {
        if (valid) {
          if (this.form.landId != undefined) {
            updateForestLand(this.form).then(response => {
              this.$modal.msgSuccess("修改成功");
              this.open = false;
              this.getList();
            });
          } else {
            addForestLand(this.form).then(response => {
              this.$modal.msgSuccess("新增成功");
              this.open = false;
              this.getList();
            });
          }
        }
      });
    },
    handleDelete(row) {
      const landIds = row.landId || this.ids;
      this.$modal.confirm('是否确认删除林地编号为"' + landIds + '"的数据项？').then(function() {
        return delForestLand(landIds);
      }).then(() => {
        this.getList();
        this.$modal.msgSuccess("删除成功");
      }).catch(() => {});
    },
    handleExport() {
      this.download('forestry/land/export', {
        ...this.queryParams
      }, `forest_land_${new Date().getTime()}.xlsx`);
    }
  }
};
</script>
