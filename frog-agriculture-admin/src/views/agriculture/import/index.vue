<template>
  <div class="app-container-sm">
    <el-card class="card-margin-bottom">
      <div slot="header" class="clearfix">
        <span>农业数据导入</span>
      </div>

      <el-upload
        class="upload-demo"
        drag
        :action="uploadUrl"
        :headers="uploadHeaders"
        :before-upload="beforeUpload"
        :on-success="handleUploadSuccess"
        :on-error="handleUploadError"
        :on-progress="handleUploadProgress"
        :limit="1"
        accept=".xlsx,.xls,.pdf,.docx,.jpg,.jpeg,.png"
      >
        <i class="el-icon-upload"></i>
        <div class="el-upload__text">将文件拖到此处，或<em>点击上传</em></div>
        <div class="el-upload__tip" slot="tip">
          支持格式：Excel(.xlsx/.xls)、PDF(.pdf)、Word(.docx)、图片(.jpg/.jpeg/.png)，文件大小不超过 100MB
        </div>
      </el-upload>

      <el-divider></el-divider>

      <div v-if="uploadResult" class="upload-result">
        <h4>导入结果</h4>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="文件名">{{ uploadResult.fileName }}</el-descriptions-item>
          <el-descriptions-item label="数据类型">{{ uploadResult.tableName }}</el-descriptions-item>
          <el-descriptions-item label="总行数">{{ uploadResult.totalRows }}</el-descriptions-item>
          <el-descriptions-item label="成功导入">{{ uploadResult.successRows }}</el-descriptions-item>
          <el-descriptions-item label="失败行数">{{ uploadResult.failedRows }}</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(uploadResult.status)">{{ uploadResult.status }}</el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <el-alert
          v-if="uploadResult.message"
          :title="uploadResult.message"
          :type="uploadResult.success ? 'success' : 'error'"
          show-icon
          style="margin-top: 20px;"
        ></el-alert>

        <div v-if="uploadResult.failedRows > 0" style="margin-top: 20px;">
          <el-button type="warning" size="small" @click="showErrors = true">查看错误详情</el-button>
        </div>
      </div>

      <el-dialog title="错误详情" :visible.sync="showErrors" width="60%">
        <el-table :data="errorList" border>
          <el-table-column label="行号" prop="rowNumber" width="80"></el-table-column>
          <el-table-column label="错误信息" prop="errorMessage"></el-table-column>
        </el-table>
      </el-dialog>
    </el-card>

    <el-card class="card-margin-bottom">
      <div slot="header" class="clearfix">
        <span>导入历史</span>
        <el-button style="float: right; padding: 3px 0" type="text" @click="handleQuery">刷新</el-button>
      </div>

      <el-table v-loading="loading" :data="recordList">
        <el-table-column label="文件名" align="center" prop="fileName" />
        <el-table-column label="文件类型" align="center" prop="fileType" width="100" />
        <el-table-column label="数据类型" align="center" prop="targetTable" />
        <el-table-column label="总行数" align="center" prop="totalRows" width="100" />
        <el-table-column label="成功" align="center" prop="successRows" width="80">
          <template slot-scope="scope">
            <span style="color: #67C23A;">{{ scope.row.successRows }}</span>
          </template>
        </el-table-column>
        <el-table-column label="失败" align="center" prop="failedRows" width="80">
          <template slot-scope="scope">
            <span v-if="scope.row.failedRows > 0" style="color: #F56C6C;">{{ scope.row.failedRows }}</span>
            <span v-else>0</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" align="center" prop="status" width="100">
          <template slot-scope="scope">
            <el-tag :type="getStatusType(scope.row.status)">{{ scope.row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="导入时间" align="center" prop="createTime" width="180" />
        <el-table-column label="操作" align="center" width="100">
          <template slot-scope="scope">
            <el-button
              size="mini"
              type="text"
              icon="el-icon-view"
              @click="handleView(scope.row)"
            >详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <pagination
        v-show="total > 0"
        :total="total"
        :page.sync="queryParams.pageNum"
        :limit.sync="queryParams.pageSize"
        @pagination="getList"
      />
    </el-card>

    <el-dialog title="导入详情" :visible.sync="detailVisible" width="70%">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="文件名">{{ detailData.fileName }}</el-descriptions-item>
        <el-descriptions-item label="文件类型">{{ detailData.fileType }}</el-descriptions-item>
        <el-descriptions-item label="文件大小">{{ formatFileSize(detailData.fileSize) }}</el-descriptions-item>
        <el-descriptions-item label="数据类型">{{ detailData.targetTable }}</el-descriptions-item>
        <el-descriptions-item label="总行数">{{ detailData.totalRows }}</el-descriptions-item>
        <el-descriptions-item label="成功行数">{{ detailData.successRows }}</el-descriptions-item>
        <el-descriptions-item label="失败行数">{{ detailData.failedRows }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(detailData.status)">{{ detailData.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="操作人">{{ detailData.createBy }}</el-descriptions-item>
        <el-descriptions-item label="导入时间">{{ detailData.createTime }}</el-descriptions-item>
      </el-descriptions>

      <div v-if="detailData.errorLog" style="margin-top: 20px;">
        <h4>错误日志</h4>
        <pre class="error-log">{{ detailData.errorLog }}</pre>
      </div>
    </el-dialog>
  </div>
</template>

<script>
import { listImportRecord, getImportRecord } from "@/api/agriculture/import";

export default {
  name: "AgricultureImport",
  data() {
    return {
      loading: false,
      uploadUrl: process.env.VUE_APP_BASE_API + "/agriculture/import/upload",
      uploadHeaders: {
        Authorization: "Bearer " + this.$store.getters.token
      },
      uploadResult: null,
      showErrors: false,
      errorList: [],
      recordList: [],
      total: 0,
      detailVisible: false,
      detailData: {},
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        fileName: null,
        fileType: null,
        status: null
      }
    };
  },
  created() {
    this.getList();
  },
  methods: {
    beforeUpload(file) {
      const isValidType = [
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-excel",
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "image/jpeg",
        "image/png",
        "image/jpg"
      ].includes(file.type);

      const isLt100M = file.size / 1024 / 1024 < 100;

      if (!isValidType) {
        this.$message.error("上传文件只能是 Excel/PDF/DOCX/图片 格式!");
        return false;
      }
      if (!isLt100M) {
        this.$message.error("上传文件大小不能超过 100MB!");
        return false;
      }
      return true;
    },
    handleUploadSuccess(response) {
      if (response.code === 200) {
        this.uploadResult = response.data;
        this.$message.success(response.msg);
        this.getList();
      } else {
        this.$message.error(response.msg);
      }
    },
    handleUploadError(error) {
      this.$message.error("上传失败: " + error.message);
    },
    handleUploadProgress(event) {
      console.log("上传进度:", event.percent);
    },
    getList() {
      this.loading = true;
      listImportRecord(this.queryParams).then(response => {
        this.recordList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    handleQuery() {
      this.queryParams.pageNum = 1;
      this.getList();
    },
    handleView(row) {
      getImportRecord(row.id).then(response => {
        this.detailData = response.data;
        this.detailVisible = true;
      });
    },
    getStatusType(status) {
      switch (status) {
        case "SUCCESS":
          return "success";
        case "PARTIAL":
          return "warning";
        case "FAILED":
          return "danger";
        default:
          return "info";
      }
    },
    formatFileSize(bytes) {
      if (!bytes) return "0 B";
      const k = 1024;
      const sizes = ["B", "KB", "MB", "GB"];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return Math.round(bytes / Math.pow(k, i) * 100) / 100 + " " + sizes[i];
    }
  }
};
</script>

<style scoped>
.upload-demo {
  width: 100%;
}

.upload-result {
  margin-top: 20px;
}

.error-log {
  background-color: #f5f5f5;
  padding: 15px;
  border-radius: 4px;
  max-height: 400px;
  overflow-y: auto;
  font-size: 12px;
  line-height: 1.5;
}
</style>
