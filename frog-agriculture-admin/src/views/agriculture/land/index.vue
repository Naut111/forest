<template>
  <div class="app-container-sm">
    <el-card v-show="showSearch"  class="card-margin-bottom">
      <el-form
        :model="queryParams"
        ref="queryForm"
        size="small"
        :inline="true"
        v-show="showSearch"
        label-width="68px"
        class="form-minus-bottom"
      >
        <el-form-item label="地块名称" prop="landName">
          <el-input
            v-model="queryParams.landName"
            placeholder="请输入地块名称"
            clearable
            @keyup.enter.native="handleQuery"
          />
        </el-form-item>
        <el-form-item label="地块类别" prop="landType">
          <el-select
            v-model="queryParams.landType"
            placeholder="请选择地块类别"
            clearable
          >
            <el-option
              v-for="dict in dict.type.agriculture_land_type"
              :key="dict.value"
              :label="dict.label"
              :value="dict.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="地块状态" prop="cropStatus">
          <el-select
            v-model="queryParams.cropStatus"
            placeholder="请选择地块状态"
            clearable
          >
            <el-option
              v-for="dict in dict.type.agriculture_land_status"
              :key="dict.value"
              :label="dict.label"
              :value="dict.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="种植作物" prop="cropName">
          <el-input
            v-model="queryParams.cropName"
            placeholder="请输入种植作物"
            clearable
            @keyup.enter.native="handleQuery"
          />
        </el-form-item>
        <el-form-item>
          <el-button
            type="primary"
            icon="el-icon-search"
            size="mini"
            @click="handleQuery"
            >搜索</el-button
          >
          <el-button icon="el-icon-refresh" size="mini" @click="resetQuery"
            >重置</el-button
          >
        </el-form-item>
         <el-form-item style="float:right;">
            <el-button
              type="primary"
              plain
              icon="el-icon-plus"
              size="mini"
              @click="handleAdd"
              v-hasPermi="['agriculture:land:add']"
              >新增</el-button
            >
         </el-form-item>
      </el-form>
    </el-card>

  <el-card class="card-padding-bottom">
    <el-table
      v-loading="loading"
      :data="landList"
    >
      <el-table-column label="地块名称" align="center" prop="landName" />
      <el-table-column label="地块类别" align="center" prop="landType">
        <template slot-scope="scope">
          <dict-tag
            :options="dict.type.agriculture_land_type"
            :value="scope.row.landType"
          />
        </template>
      </el-table-column>
      <el-table-column label="地块状态" align="center" prop="cropStatus">
        <template slot-scope="scope">
          <dict-tag
            :options="dict.type.agriculture_land_status"
            :value="scope.row.cropStatus"
          />
        </template>
      </el-table-column>
      <el-table-column label="种植作物" align="center" prop="cropName" />
      <el-table-column
        label="操作"
        align="center"
        class-name="small-padding fixed-width"
      >
        <template slot-scope="scope">
          <el-button
            size="small"
            class="padding-5"
            type="primary"
            icon="el-icon-edit"
            @click="handleUpdate(scope.row)"
            v-hasPermi="['agriculture:land:edit']"
            >修改</el-button
          >
          <el-button
            size="small"
            class="padding-5"
            type="danger"
            icon="el-icon-delete"
            @click="handleDelete(scope.row)"
            v-hasPermi="['agriculture:land:remove']"
            >删除</el-button
          >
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
    <!-- 添加或修改地块对话框 -->
    <el-dialog v-if="open" :title="title" :visible.sync="open" width="1200px" append-to-body :close-on-click-modal="false">
      <div class="map-form">
        <!-- GeoJSON 上传区域 -->
        <div class="geojson-upload-container">
          <div class="upload-area" @click="triggerFileInput">
            <i class="el-icon-upload"></i>
            <div class="upload-text">
              将 GeoJSON 文件拖到此处，或<em>点击选择文件</em>
            </div>
            <div class="upload-tip">
              支持 .json / .geojson 文件格式，支持 MultiPolygon 和 Polygon 格式
            </div>
          </div>
          
          <!-- 隐藏的文件输入 -->
          <input
            ref="fileInput"
            type="file"
            accept=".json,.geojson"
            style="display: none"
            @change="handleFileSelect"
          />
          
          <!-- 文件上传后的预览信息 -->
          <div v-if="geojsonData" class="geojson-preview">
            <el-alert
              :title="`已加载 ${geojsonData.features.length} 个地块`"
              type="success"
              show-icon
              :closable="false">
              <template slot="default">
                <div class="preview-info">
                  <div v-if="previewInfo" class="info-item">
                    <span class="label">地块数量:</span>
                    <span class="value">{{ previewInfo.count }}</span>
                  </div>
                  <div v-if="previewInfo" class="info-item">
                    <span class="label">坐标点数:</span>
                    <span class="value">{{ previewInfo.totalPoints }}</span>
                  </div>
                </div>
              </template>
            </el-alert>
          </div>
        </div>
        
        <div class="form-container">
          <el-form ref="form" :model="form" :rules="rules" label-width="120px">
          <el-form-item label="地块名称" prop="landName">
            <el-input v-model="form.landName" placeholder="请输入地块名称" />
          </el-form-item>
          <el-form-item label="地块类别" prop="landType">
            <el-select v-model="form.landType" placeholder="请选择地块类别">
              <el-option
                v-for="dict in dict.type.agriculture_land_type"
                :key="dict.value"
                :label="dict.label"
                :value="dict.value"
              ></el-option>
            </el-select>
          </el-form-item>

          <el-form-item label="地块面积" prop="landArea">
            <el-input v-model="form.landArea" placeholder="请输入地块面积">
              <template slot="append">亩</template>
            </el-input>
          </el-form-item>
          <el-form-item label="边框宽度" prop="strokeWeight">
            <el-slider v-model="form.strokeWeight" :step="1" :max="5"></el-slider>
          </el-form-item>
          <el-form-item label="边框颜色" prop="strokeColor">
            <el-color-picker
              v-model="form.strokeColor"
            ></el-color-picker>
          </el-form-item>
          <el-form-item label="边框透明度" prop="strokeOpacity">
            <el-slider v-model="form.strokeOpacity" :step="0.1" :max="1" ></el-slider>
          </el-form-item>
          <el-form-item label="地块颜色" prop="fillColor">
            <el-color-picker
              v-model="form.fillColor"
            ></el-color-picker>
          </el-form-item>
          <el-form-item label="地块透明度" prop="drawBoder">
            <el-slider v-model="form.fillOpacity" :step="0.1" :max="1" ></el-slider>
          </el-form-item>
          
          <el-divider></el-divider>
          
          <!-- 附件上传 -->
          <el-form-item label="附件上传">
            <file-upload
              v-model="form.attachments"
              :limit="10"
              :file-size="10"
              :file-type="['doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'pdf', 'jpg', 'png', 'zip', 'rar']"
              @input="handleAttachmentsInput"
            />
            <div class="upload-tip" style="margin-top: 5px;">
              支持上传合同、证书等附件，单个文件不超过 10MB
            </div>
          </el-form-item>
          </el-form>
        </div>
      </div>
      <div slot="footer" class="dialog-footer">
        <el-button type="primary" @click="submitForm">确 定</el-button>
        <el-button @click="cancel">取 消</el-button>
      </div>
    </el-dialog>
  </el-card>
  </div>
</template>

<script>
import {
  listLand,
  getLand,
  delLand,
  addLand,
  updateLand,
} from "@/api/agriculture/land";
import { listAttachmentsByLandId, addAttachment, delAttachment } from "@/api/agriculture/attachment";
import { getToken } from "@/utils/auth";
import FileUpload from "@/components/FileUpload";

export default {
  name: "Land",
  components: {
    FileUpload
  },
  dicts: ["agriculture_land_status", "agriculture_land_type"],
  data() {
    return {
      // 遮罩层
      loading: true,
      // 选中数组
      ids: [],
      // 非单个禁用
      single: true,
      // 非多个禁用
      multiple: true,
      // 显示搜索条件
      showSearch: true,
      // 总条数
      total: 0,
      // 地块表格数据
      landList: [],
      // 弹出层标题
      title: "",
      // 是否显示弹出层
      open: false,
      //导入参数
      upload: {
        // 是否显示弹出层（地块导入）
        open: false,
        // 弹出层标题（地块导入）
        title: "",
        // 是否禁用上传
        isUploading: false,
        // 是否更新已经存在的地块数据
        updateSupport: 0,
        // 设置上传的请求头部
        headers: { Authorization: "Bearer " + getToken() },
        // 上传的地址
        url: process.env.VUE_APP_BASE_API + "/agriculture/land/importData",
      },
      map: {
        //是否显示弹出层（地图绘制）
        open: false,
        //弹出层标题（地图绘制）
        title: "",
      },
      // 查询参数
      queryParams: {
        pageNum: 1,
        pageSize: 10,
        landName: null,
        landType: null,
        cropStatus: null,
        cropName: null,
      },
      // 表单参数
      form: {},
      // 表单校验
      rules: {
        landName:[{ required: true, message: '请输入地块名称', trigger: 'blur' }],
        landType:[{ required: true, message: '请输入地块', trigger: 'blur' }],
        landArea:[{ required: true, message: '请输入地块面积', trigger: 'blur' }],
      },
      // GeoJSON 相关
      geojsonData: null,
      fileList: [],
      previewInfo: null,
      uploadedFile: null
    };
  },
  computed:{},
  created() {
    this.getList();
  },
  methods: {

    /** 查询地块列表 */
    getList() {
      this.loading = true;
      listLand(this.queryParams).then((response) => {
        this.landList = response.rows;
        this.total = response.total;
        this.loading = false;
      });
    },
    // 取消按钮
    cancel() {
      this.open = false;
      this.reset();
    },
    // 表单重置
    reset() {
      this.form = {
        landId: null,
        landName: null,
        landType: null,
        landArea: null,
        strokeWeight: 1,
        strokeColor: '#1AC233',
        strokeOpacity:0.8,
        landPath: null,
        fillColor: '#094015',
        fillOpacity:0.8,
        remark: null,
        status: "0",
        orderNum: null,
        createBy: null,
        createTime: null,
        updateBy: null,
        updateTime: null,
        delFlag: null,
        attachments: [] // 附件列表
      };
      this.resetForm("form");
    },
    /** 处理附件输入 */
    handleAttachmentsInput(value) {
      // 确保 attachments 始终是数组格式
      if (!value) {
        this.form.attachments = [];
      } else if (Array.isArray(value)) {
        this.form.attachments = value;
      } else if (typeof value === 'string') {
        // 如果是字符串，转换为数组
        if (value.trim() === '') {
          this.form.attachments = [];
        } else {
          this.form.attachments = value.split(',').map(url => ({
            name: url.split('/').pop(),
            url: url
          }));
        }
      } else {
        this.form.attachments = [value];
      }
      console.log('附件输入:', this.form.attachments);
    },
    /** 搜索按钮操作 */
    handleQuery() {
      this.queryParams.pageNum = 1;
      this.getList();
    },
    /** 重置按钮操作 */
    resetQuery() {
      this.resetForm("queryForm");
      this.handleQuery();
    },
    /** 修改按钮操作 */
    handleUpdate(row) {
      this.reset();
      const landId = row.landId || this.ids;
      getLand(landId).then((response) => {
        this.form = response.data;
        // 加载该地块的附件列表
        this.loadAttachments(landId);
        this.open = true;
        this.title = "修改地块";
        console.log('修改地块，加载数据:', this.form);
      });
    },
    
    /** 加载附件列表 */
    loadAttachments(landId) {
      listAttachmentsByLandId(landId).then(response => {
        const attachments = response.data || [];
        console.log('加载到的附件列表:', attachments);
        
        // 转换为 FileUpload 组件需要的格式
        this.form.attachments = attachments.map(att => ({
          name: att.fileName,
          url: att.fileUrl,
          uid: att.attachmentId
        }));
      }).catch(error => {
        console.error('加载附件失败:', error);
      });
    },
    /** 删除按钮操作 */
    handleDelete(row) {
      const landIds = row.landId || this.ids;
      this.$modal
        .confirm('是否确认删除地块编号为"' + landIds + '"的数据项？')
        .then(() => {
          return delLand(landIds);
        })
        .then(() => {
          this.getList();
          this.$modal.msgSuccess("删除成功");
        })
        .catch(() => {});
    },
    // 提交上传文件
    submitFileForm() {
      this.$refs.upload.submit();
    },
    
    // ========== GeoJSON 处理方法 ==========
    /** 新增按钮操作 */
    handleAdd() {
      this.reset();
      this.open = true;
      this.title = "添加地块";
      // 确保新增时 landPath 为空
      this.form.landPath = null;
      // 重置 GeoJSON 相关数据
      this.geojsonData = null;
      this.fileList = [];
      this.previewInfo = null;
      this.uploadedFile = null;
    },
    
    /** 触发文件选择 */
    triggerFileInput() {
      console.log('===== 触发文件选择 =====');
      this.$refs.fileInput.click();
    },
    
    /** 处理文件选择 */
    handleFileSelect(event) {
      console.log('===== 处理文件选择 =====');
      const file = event.target.files[0];
      console.log('选择的文件:', file);
      
      if (!file) {
        return;
      }
      
      // 更新文件列表（用于显示）
      this.fileList = [{
        name: file.name,
        size: file.size
      }];
      
      this.uploadedFile = file;
      this.parseGeoJSON(file);
      
      // 清空 input，允许重复选择同一文件
      event.target.value = '';
    },
    
    /** 上传前处理 */
    handleBeforeUpload(file) {
      console.log('===== 上传前处理 =====');
      console.log('文件对象:', file);
      console.log('文件名:', file.name);
      console.log('文件大小:', file.size);
      
      this.uploadedFile = file;
      this.parseGeoJSON(file);
      
      // 返回 false 阻止自动上传
      return false;
    },
    
    /** 处理 GeoJSON 文件上传 */
    handleGeojsonUpload(file) {
      console.log('===== 处理 GeoJSON 文件上传 =====');
      console.log('文件对象:', file);
      console.log('原始文件:', file.file);
      this.uploadedFile = file.file;
      this.parseGeoJSON(file.file);
    },
    
    /** 文件改变处理 */
    handleFileChange(file, fileList) {
      console.log('===== 文件改变 =====');
      console.log('文件:', file);
      console.log('文件列表:', fileList);
      this.fileList = fileList;
    },
    
    /** 文件移除处理 */
    handleFileRemove(file, fileList) {
      console.log('===== 文件移除 =====');
      this.fileList = fileList;
      this.geojsonData = null;
      this.previewInfo = null;
      this.uploadedFile = null;
      this.form.landPath = null;
      this.form.landName = null;
      this.form.landArea = null;
    },
    
    /** 解析 GeoJSON 文件 */
    parseGeoJSON(file) {
      console.log('===== 开始解析 GeoJSON 文件 =====');
      console.log('文件对象:', file);
      console.log('文件名:', file.name);
      console.log('文件大小:', file.size);
      
      const reader = new FileReader();
      reader.onload = (e) => {
        console.log('文件读取完成');
        console.log('文件内容:', e.target.result);
        
        try {
          const geojson = JSON.parse(e.target.result);
          console.log('JSON 解析成功:', geojson);
          
          this.validateGeoJSON(geojson);
          this.geojsonData = geojson;
          console.log('geojsonData 已设置:', this.geojsonData);
          
          this.extractInfoFromGeoJSON(geojson);
          console.log('信息提取完成');
          console.log('最终 form.landPath:', this.form.landPath);
          
          this.$message.success('GeoJSON 文件解析成功');
        } catch (error) {
          console.error('GeoJSON 解析失败:', error);
          this.$message.error('GeoJSON 文件格式错误：' + error.message);
          this.geojsonData = null;
          this.fileList = [];
        }
      };
      
      reader.onerror = (error) => {
        console.error('文件读取失败:', error);
        this.$message.error('文件读取失败');
      };
      
      console.log('开始读取文件...');
      reader.readAsText(file);
    },
    
    /** 验证 GeoJSON 格式 */
    validateGeoJSON(geojson) {
      if (!geojson.type || geojson.type !== 'FeatureCollection') {
        throw new Error('无效的 GeoJSON 格式：必须是 FeatureCollection 类型');
      }
      
      if (!geojson.features || !Array.isArray(geojson.features)) {
        throw new Error('无效的 GeoJSON 格式：缺少 features 数组');
      }
      
      const validTypes = ['Polygon', 'MultiPolygon'];
      const hasValidGeometry = geojson.features.some(feature => {
        return feature.geometry && validTypes.includes(feature.geometry.type);
      });
      
      if (!hasValidGeometry) {
        throw new Error('无效的 GeoJSON 格式：不包含 Polygon 或 MultiPolygon 几何体');
      }
    },
    
    /** 从 GeoJSON 提取信息 */
    extractInfoFromGeoJSON(geojson) {
      console.log('===== 开始提取 GeoJSON 信息 =====');
      console.log('GeoJSON 数据:', geojson);
      
      let totalPoints = 0;
      let coordinates = [];
      
      geojson.features.forEach((feature, index) => {
        console.log(`处理第 ${index + 1} 个 feature:`, feature);
        console.log('几何类型:', feature.geometry?.type);
        
        if (feature.geometry && feature.geometry.type === 'Polygon') {
          // Polygon 的 coordinates 是三维数组，需要取第一个环（外环）
          coordinates = feature.geometry.coordinates[0];
          totalPoints += coordinates.length;
          console.log('Polygon 坐标（外环）:', coordinates);
        } else if (feature.geometry && feature.geometry.type === 'MultiPolygon') {
          // MultiPolygon 的 coordinates 是四维数组，需要取第一个多边形的第一个环
          coordinates = feature.geometry.coordinates[0][0];
          totalPoints += coordinates.length;
          console.log('MultiPolygon 坐标（第一个多边形的第一个环）:', coordinates);
        }
        
        // 提取属性信息（如果有）
        if (feature.properties) {
          if (feature.properties.name && !this.form.landName) {
            this.form.landName = feature.properties.name;
            console.log('提取地块名称:', this.form.landName);
          }
          if (feature.properties.area && !this.form.landArea) {
            this.form.landArea = feature.properties.area;
            console.log('提取地块面积:', this.form.landArea);
          }
        }
      });
      
      console.log('最终坐标:', coordinates);
      console.log('坐标数组长度:', coordinates.length);
      
      // 验证坐标格式
      if (coordinates.length > 0 && Array.isArray(coordinates[0])) {
        console.log('坐标格式正确，是二维数组');
        console.log('第一个坐标点:', coordinates[0]);
      } else {
        console.error('坐标格式错误！应该是 [[lng, lat], ...] 的二维数组');
        console.error('当前坐标:', coordinates);
        throw new Error('坐标格式错误');
      }
      
      // 将坐标转换为地块路径格式
      const pathStr = this.coordinatesToPath(coordinates);
      console.log('转换后的路径字符串:', pathStr);
      
      this.form.landPath = pathStr;
      console.log('设置的 landPath:', this.form.landPath);
      
      this.previewInfo = {
        count: geojson.features.length,
        totalPoints: totalPoints
      };
      
      console.log('预览信息:', this.previewInfo);
      console.log('===== GeoJSON 信息提取完成 =====');
    },
    
    /** 将坐标转换为路径字符串 */
    coordinatesToPath(coordinates) {
      console.log('===== 开始转换坐标为路径 =====');
      console.log('原始坐标:', coordinates);
      
      // coordinates 可能是 [lng, lat] 的数组
      const pathArray = coordinates.map(coord => {
        console.log('处理坐标:', coord);
        return `${coord[0]},${coord[1]}`;
      });
      const pathStr = pathArray.join(';'); // 使用分号分隔，符合 parsePath 的格式
      console.log('转换后的路径字符串:', pathStr);
      return pathStr;
    },
    
    /** 提交按钮 */
    submitForm() {
      console.log('===== 开始提交表单 =====');
      console.log('当前 form.landPath:', this.form.landPath);
      console.log('当前 form.attachments:', this.form.attachments);
      
      // 检查是否有 GeoJSON 数据或 landPath
      if (!this.form.landPath) {
        console.log('landPath 为空，拒绝提交');
        this.$message.warning('请上传 GeoJSON 文件');
        return;
      }
      
      console.log('landPath 验证通过，开始表单验证');
      
      this.$refs["form"].validate((valid) => {
        console.log('表单验证结果:', valid);
        if (valid) {
          console.log('===== 提交表单 =====');
          console.log('提交前的表单数据:', JSON.parse(JSON.stringify(this.form)));
          
          // 确保 landPath 被正确设置
          const submitData = {
            landName: this.form.landName,
            landType: this.form.landType,
            landArea: this.form.landArea,
            strokeWeight: this.form.strokeWeight,
            strokeColor: this.form.strokeColor,
            strokeOpacity: this.form.strokeOpacity,
            landPath: this.form.landPath,
            fillColor: this.form.fillColor,
            fillOpacity: this.form.fillOpacity,
            remark: this.form.remark,
            status: this.form.status,
            orderNum: this.form.orderNum
          };
          
          console.log('实际提交的数据:', submitData);
          
          if (this.form.landId != null) {
            // 修改地块
            submitData.landId = this.form.landId;
            updateLand(submitData).then((response) => {
              this.$modal.msgSuccess("修改成功");
              
              // 处理附件的增删
              if (this.form.landId) {
                this.updateAttachments(this.form.landId);
              }
              
              this.open = false;
              this.getList();
            });
          } else {
            // 新增地块
            addLand(submitData).then((response) => {
              this.$modal.msgSuccess("新增成功");
              
              // 如果有附件，保存附件信息
              if (this.form.attachments && this.form.attachments.length > 0) {
                const landId = response.data; // 假设返回的是 landId
                this.saveAttachments(landId);
              }
              
              this.open = false;
              this.getList();
            });
          }
          console.log('==================');
        } else {
          console.log('表单验证失败');
        }
      });
    },
    
    /** 保存附件信息 */
    saveAttachments(landId) {
      console.log('开始保存附件，地块 ID:', landId);
      console.log('附件列表:', this.form.attachments);
      
      if (!this.form.attachments || this.form.attachments.length === 0) {
        return;
      }
      
      // 遍历附件列表，逐个保存
      this.form.attachments.forEach((attachment, index) => {
        const attachmentData = {
          landId: landId,
          fileName: attachment.name,
          fileUrl: attachment.url,
          fileType: this.getFileType(attachment.name),
          fileSize: attachment.size || 0
        };
        
        console.log(`保存第 ${index + 1} 个附件:`, attachmentData);
        
        addAttachment(attachmentData).then(response => {
          console.log(`附件 ${index + 1} 保存成功`);
        }).catch(error => {
          console.error(`附件 ${index + 1} 保存失败:`, error);
        });
      });
    },
    
    /** 根据文件名获取文件类型 */
    getFileType(fileName) {
      if (!fileName) return '其他';
      const extension = fileName.split('.').pop().toLowerCase();
      if (['doc', 'docx'].includes(extension)) return '合同';
      if (['jpg', 'jpeg', 'png', 'gif'].includes(extension)) return '图片';
      if (['pdf'].includes(extension)) return '证书';
      return '其他';
    },
    
    /** 更新附件（增删） */
    updateAttachments(landId) {
      console.log('开始更新附件，地块 ID:', landId);
      
      // 确保 attachments 是数组
      if (!this.form.attachments) {
        this.form.attachments = [];
      } else if (!Array.isArray(this.form.attachments)) {
        console.error('attachments 不是数组:', this.form.attachments);
        this.form.attachments = [];
      }
      
      // 获取原始附件列表（从后台加载的，有 uid 且是数字）
      const originalAttachmentIds = this.form.attachments
        .filter(att => att.uid && typeof att.uid === 'number')
        .map(att => att.uid);
      
      // 当前保留的附件 ID（用户没有删除的）
      const currentAttachmentIds = this.form.attachments
        .filter(att => att.uid && typeof att.uid === 'number')
        .map(att => att.uid);
      
      // 计算需要删除的附件 ID（原始有但现在没有的）
      const deletedAttachmentIds = originalAttachmentIds.filter(
        id => !currentAttachmentIds.includes(id)
      );
      
      console.log('保留的附件 ID:', currentAttachmentIds);
      console.log('需要删除的附件 ID:', deletedAttachmentIds);
      
      // 删除附件
      if (deletedAttachmentIds.length > 0) {
        deletedAttachmentIds.forEach(attachmentId => {
          console.log('删除附件:', attachmentId);
          delAttachment(attachmentId).then(response => {
            console.log(`附件 ${attachmentId} 删除成功`);
          }).catch(error => {
            console.error(`附件 ${attachmentId} 删除失败:`, error);
            this.$message.error(`删除附件失败`);
          });
        });
      }
      
      // 新附件（没有 uid 或 uid 是字符串的是新上传的）
      const newAttachments = this.form.attachments.filter(att => !att.uid || typeof att.uid === 'string');
      
      console.log('新附件数量:', newAttachments.length);
      
      // 保存新附件
      if (newAttachments.length > 0) {
        newAttachments.forEach((attachment, index) => {
          const attachmentData = {
            landId: landId,
            fileName: attachment.name,
            fileUrl: attachment.url,
            fileType: this.getFileType(attachment.name),
            fileSize: attachment.size || 0
          };
          
          console.log(`保存新附件 ${index + 1}:`, attachmentData);
          
          addAttachment(attachmentData).then(response => {
            console.log(`新附件 ${index + 1} 保存成功`);
          }).catch(error => {
            console.error(`新附件 ${index + 1} 保存失败:`, error);
            this.$message.error(`保存附件 ${attachment.name} 失败`);
          });
        });
      }
      
      // 如果没有附件变化，也给出提示
      if (deletedAttachmentIds.length === 0 && newAttachments.length === 0) {
        console.log('附件没有变化');
      }
    },
  },
};
</script>

<style lang="scss" scoped>
.map-form {
  display: flex;
  gap: 20px;
  max-height: 600px;
  overflow-y: auto;
  padding: 10px;
}

.form-container {
  width: 450px;
  flex-shrink: 0;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 20px;
  max-height: 580px;
  overflow-y: auto;
}

/* GeoJSON 上传样式 */
.geojson-upload-container {
  flex: 1;
  min-width: 400px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.upload-area {
  border: 2px dashed #d9dce1;
  border-radius: 12px;
  padding: 50px 30px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #f6f8fb 0%, #f0f2f7 100%);
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(circle, rgba(64,158,255,0.05) 0%, transparent 70%);
    opacity: 0;
    transition: opacity 0.3s ease;
  }
  
  &:hover {
    border-color: #409EFF;
    box-shadow: 0 4px 12px rgba(64,158,255,0.15);
    transform: translateY(-2px);
    
    &::before {
      opacity: 1;
    }
    
    .el-icon-upload {
      color: #409EFF;
      transform: scale(1.1);
    }
  }
  
  &:active {
    transform: translateY(0);
  }
  
  .el-icon-upload {
    font-size: 72px;
    color: #c0c4cc;
    margin-bottom: 20px;
    transition: all 0.3s ease;
    position: relative;
    z-index: 1;
  }
  
  .upload-text {
    font-size: 15px;
    color: #606266;
    margin-bottom: 10px;
    font-weight: 500;
    position: relative;
    z-index: 1;
    
    em {
      color: #409EFF;
      font-style: normal;
      font-weight: 600;
    }
  }
  
  .upload-tip {
    font-size: 12px;
    color: #909399;
    margin-top: 12px;
    line-height: 1.5;
    position: relative;
    z-index: 1;
  }
}

.geojson-preview {
  animation: slideDown 0.3s ease;
  
  .el-alert {
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(103,194,58,0.15);
  }
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.preview-info {
  padding: 8px 0;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  padding: 8px 12px;
  background: #f5f7fa;
  border-radius: 6px;
  transition: background 0.2s ease;
  
  &:hover {
    background: #ecf5ff;
  }
  
  &:last-child {
    margin-bottom: 0;
  }
  
  .label {
    font-weight: 600;
    color: #606266;
    font-size: 13px;
    display: flex;
    align-items: center;
    gap: 6px;
    
    &::before {
      content: '📊';
      font-size: 14px;
    }
  }
  
  .value {
    color: #67C23A;
    font-weight: 600;
    font-size: 14px;
    background: #f0f9ff;
    padding: 4px 10px;
    border-radius: 4px;
  }
}

/* 禁用状态的输入框样式调整 */
.el-input.is-disabled .el-input__inner,
.el-select.is-disabled .el-input__inner {
  background-color: #f5f7fa;
  color: #606266;
  cursor: not-allowed;
}

/* 美化表单滚动条 */
.form-container::-webkit-scrollbar {
  width: 6px;
}

.form-container::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.form-container::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 3px;
  
  &:hover {
    background: #909399;
  }
}

/* 美化地图区域滚动条 */
.map-form::-webkit-scrollbar {
  width: 6px;
}

.map-form::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.map-form::-webkit-scrollbar-thumb {
  background: #c0c4cc;
  border-radius: 3px;
  
  &:hover {
    background: #909399;
  }
}

/* 对话框底部按钮 */
.dialog-footer {
  padding-top: 10px;
  border-top: 1px solid #ebeef5;
}
</style>