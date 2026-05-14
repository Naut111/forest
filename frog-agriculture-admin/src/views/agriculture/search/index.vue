<template>
  <div class="app-container-sm">
    <el-card class="card-margin-bottom">
      <div slot="header" class="clearfix">
        <span>农业知识库检索</span>
      </div>

      <!-- 搜索区域 -->
      <div class="search-area">
        <el-input
          v-model="searchQuery"
          placeholder="请输入检索内容，例如：水稻稻瘟病的防治方法"
          size="large"
          clearable
          @keyup.enter.native="handleSearch"
          @clear="handleClear"
        >
          <el-button slot="append" icon="el-icon-search" @click="handleSearch">检索</el-button>
        </el-input>

        <!-- 高级选项 -->
        <div class="search-options">
          <el-form :inline="true" size="small">
            <el-form-item label="返回数量">
              <el-select v-model="searchOptions.topk" style="width: 100px;">
                <el-option label="3条" :value="3"></el-option>
                <el-option label="5条" :value="5"></el-option>
                <el-option label="10条" :value="10"></el-option>
                <el-option label="20条" :value="20"></el-option>
              </el-select>
            </el-form-item>
            <el-form-item label="最小相似度">
              <el-slider
                v-model="searchOptions.minScore"
                :min="0"
                :max="1"
                :step="0.05"
                :show-tooltip="true"
                style="width: 200px;"
              ></el-slider>
            </el-form-item>
          </el-form>
        </div>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-area">
        <i class="el-icon-loading"></i>
        <span>正在检索中...</span>
      </div>

      <!-- 语义回答 -->
      <div v-if="searchResult && searchResult.answer" class="answer-area">
        <el-card shadow="always" class="answer-card">
          <div slot="header" class="answer-header">
            <i class="el-icon-chat-dot-round"></i>
            <span>智能回答</span>
          </div>
          <div class="answer-content" v-html="formatAnswer(searchResult.answer)"></div>
        </el-card>
      </div>

      <!-- 搜索统计 -->
      <div v-if="searchResult && searchResult.total > 0" class="search-stats">
        <el-divider content-position="left">
          <span style="color: #909399; font-size: 13px;">参考来源（{{ searchResult.total }} 条）</span>
        </el-divider>
      </div>

      <!-- 搜索结果 -->
      <div v-if="searchResult && searchResult.items && searchResult.items.length > 0" class="search-results">
        <el-timeline>
          <el-timeline-item
            v-for="(item, index) in searchResult.items"
            :key="index"
            :timestamp="`相似度: ${(item.score * 100).toFixed(2)}%`"
            placement="top"
          >
            <el-card shadow="hover" class="result-card">
              <div class="result-header">
                <el-tag size="mini" type="success">{{ (item.score * 100).toFixed(2) }}%</el-tag>
              </div>

              <div v-if="item.chunk_content" class="result-content">
                <div v-html="formatContent(item.chunk_content)"></div>
              </div>

              <div class="result-footer">
                <el-button
                  type="text"
                  size="mini"
                  @click="toggleDetail(index)"
                >
                  {{ showDetail[index] ? '隐藏' : '查看' }}详细信息
                </el-button>
                <div v-if="showDetail[index]" class="detail-info">
                  <el-tag size="mini" type="info">文档 ID: {{ item.doc_id }}</el-tag>
                  <el-tag size="mini" type="info">片段 ID: {{ item.chunk_id }}</el-tag>
                </div>
              </div>
            </el-card>
          </el-timeline-item>
        </el-timeline>
      </div>

      <!-- 无结果提示 -->
      <div v-if="searchResult && searchResult.total === 0" class="no-result">
        <el-empty description="未找到相关结果，请尝试调整检索条件"></el-empty>
      </div>

      <!-- 错误提示 -->
      <div v-if="errorMessage" class="error-message">
        <el-alert
          :title="errorMessage"
          type="error"
          :closable="false"
          show-icon
        ></el-alert>
      </div>
    </el-card>

    <!-- 快速检索示例 -->
    <el-card class="card-margin-bottom">
      <div slot="header" class="clearfix">
        <span>快速检索示例</span>
      </div>
      <div class="quick-search">
        <el-tag
          v-for="(example, index) in quickExamples"
          :key="index"
          class="example-tag"
          @click="quickSearch(example)"
        >
          {{ example }}
        </el-tag>
      </div>
    </el-card>
  </div>
</template>

<script>
import { searchAgriculture } from "@/api/agriculture/search";

export default {
  name: "AgricultureSearch",
  data() {
    return {
      loading: false,
      searchQuery: "",
      searchResult: null,
      errorMessage: "",
      searchOptions: {
        topk: 5,
        minScore: 0.1,
        includeQuote: true,
        quoteMaxChars: 200
      },
      quickExamples: [
        "水稻稻瘟病的防治方法",
        "小麦蚜虫用什么药",
        "干旱灾害应对措施",
        "农药残留检测标准",
        "有机肥料使用方法",
        "温室大棚建设要点",
        "农产品质量安全追溯",
        "农业补贴政策"
      ],
      showDetail: {}
    };
  },
  methods: {
    toggleDetail(index) {
      this.$set(this.showDetail, index, !this.showDetail[index]);
    },
    
    formatAnswer(content) {
      if (!content) return '';
      return content.replace(/\n/g, '<br>');
    },
    
    formatContent(content) {
      if (!content) return '';
      
      if (content.includes('<table>')) {
        const text = content.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
        return `<p>${text}</p>`;
      }
      
      return content.replace(/\n/g, '<br>');
    },
    
    handleSearch() {
      if (!this.searchQuery.trim()) {
        this.$message.warning("请输入检索内容");
        return;
      }

      this.loading = true;
      this.errorMessage = "";
      this.searchResult = null;
      this.showDetail = {};

      const requestData = {
        query: this.searchQuery.trim(),
        topk: this.searchOptions.topk,
        min_score: this.searchOptions.minScore
      };

      searchAgriculture(requestData)
        .then(response => {
          this.loading = false;
          if (response.success) {
            this.searchResult = response;
            if (response.answer) {
              this.$message.success("检索成功");
            } else {
              this.$message.success(`检索成功，找到 ${response.total} 条结果`);
            }
          } else {
            this.errorMessage = response.error || "检索失败";
            this.$message.error(this.errorMessage);
          }
        })
        .catch(error => {
          this.loading = false;
          this.errorMessage = error.message || "检索请求失败";
          this.$message.error(this.errorMessage);
          console.error("检索错误:", error);
        });
    },

    quickSearch(example) {
      this.searchQuery = example;
      this.handleSearch();
    },

    handleClear() {
      this.searchQuery = "";
      this.searchResult = null;
      this.errorMessage = "";
      this.showDetail = {};
    }
  }
};
</script>

<style scoped>
.search-area {
  margin-bottom: 20px;
}

.search-options {
  margin-top: 15px;
  padding: 10px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.search-stats {
  margin-bottom: 15px;
}

.loading-area {
  text-align: center;
  padding: 40px;
  color: #909399;
}

.loading-area i {
  font-size: 24px;
  margin-right: 10px;
}

.answer-area {
  margin-bottom: 25px;
}

.answer-card {
  border: 1px solid #e6a23c;
}

.answer-card >>> .el-card__header {
  background-color: #fdf6ec;
  border-bottom: 1px solid #e6a23c;
}

.answer-header {
  color: #e6a23c;
  font-weight: bold;
  font-size: 15px;
}

.answer-header i {
  margin-right: 6px;
}

.answer-content {
  padding: 10px 0;
  line-height: 1.8;
  color: #303133;
  font-size: 14px;
}

.result-card {
  margin-bottom: 15px;
}

.result-header {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  margin-bottom: 10px;
}

.result-content {
  margin: 15px 0;
  padding: 10px;
  background-color: #f5f7fa;
  border-radius: 4px;
  border-left: 3px solid #409EFF;
}

.result-content p {
  margin: 0;
  line-height: 1.6;
  color: #606266;
}

.result-footer {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 10px;
}

.detail-info {
  display: flex;
  gap: 10px;
  padding-top: 5px;
  border-top: 1px dashed #e4e7ed;
}

.no-result {
  padding: 40px 0;
}

.error-message {
  margin-top: 20px;
}

.quick-search {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.example-tag {
  cursor: pointer;
  transition: all 0.3s;
}

.example-tag:hover {
  transform: translateY(-2px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
</style>
