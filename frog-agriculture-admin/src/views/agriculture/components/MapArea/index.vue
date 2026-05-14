<template>
    <div class="map_demo" ref="myMap" @contextmenu.prevent>
      <div id="indexMap" class="indexMap" @mouseover="drawer3==true?followPointShow=true:''" @mouseleave="drawer3==true?followPointShow=false:''" @contextmenu.prevent></div>
      
      <!-- 地块列表折叠菜单 -->
      <div class="land-list-panel" :class="{collapsed: landListCollapsed}">
        <div class="panel-header" @click="toggleLandList">
          <i class="toggle-icon" :class="landListCollapsed ? 'el-icon-right' : 'el-icon-bottom'"></i>
          <span class="panel-title">{{ landListCollapsed ? '地块列表' : '地块列表' }}</span>
          <span class="land-count">{{ area.length }} 个地块</span>
        </div>
        <div class="panel-body" v-show="!landListCollapsed">
          <el-input 
            v-model="landSearchKeyword" 
            placeholder="搜索地块名称..." 
            prefix-icon="el-icon-search" 
            size="small"
            clearable
            class="land-search"
          />
          <el-scrollbar class="land-list-scrollbar" max-height="400px">
            <div class="land-item" 
                 v-for="land in filteredLandList" 
                 :key="land.landId"
                 @click="focusLand(land)"
                 :class="{active: currentFocusLandId === land.landId}">
              <div class="land-info">
                <div class="land-name">
                  <i class="el-icon-location-outline"></i>
                  {{ land.landName }}
                </div>
                <div class="land-meta">
                  <span class="land-type" v-if="land.landType">{{ getLandTypeLabel(land.landType) }}</span>
                  <span class="land-area" v-if="land.landArea">{{ land.landArea }} 亩</span>
                </div>
              </div>
              <i class="el-icon-right arrow-icon"></i>
            </div>
            <div class="empty-tip" v-if="filteredLandList.length === 0">
              <i class="el-icon-document-delete"></i>
              <span>暂无地块</span>
            </div>
          </el-scrollbar>
        </div>
      </div>
      
      <div class="operate">
        <el-popover
          placement="right-start"
          width="400"
          trigger="click"
          title="地址搜索"
          v-model="isShow"
          >
          <div class="search" v-if="type">
            <i class="el-icon-sort" @click="changeType"></i>
            <el-autocomplete
              style="width: 100%"
              v-model="address"
              :fetch-suggestions="fetchLocationData"
              placeholder="请输入查询关键字"
              @select="handleSelect"
              class="margin-tb-6"
            >
            <i slot="prefix" class="el-input__icon el-icon-search"></i>
            </el-autocomplete>
          </div>
          <div v-else class="coordinate">
            <el-alert class="margin-tb-12" show-icon title="该系统采用GCJ-02坐标系，请输入该坐标系的数值" type="warning" :closable="false"></el-alert>
            <div class="search">
              <i class="el-icon-sort" @click="changeType"></i>
              <el-input style="width:150px" placeholder="经度" v-model="xValue"></el-input>
              <el-input style="width:150px" placeholder="纬度" v-model="yValue"></el-input>
              <el-button type="text" @click="analysis">搜索</el-button>
            </div>
            <div class="list" v-show="place.length>0">
              <div v-for="(item,index) in place" :key="index" @click="goTo"><i class="el-icon-location-information"></i>{{item}}</div>
            </div>
          </div>
          <el-tooltip slot="reference" transition="el-zoom-in-center" class="item" effect="dark" content="搜索" placement="right">
            <i class="btn el-icon-search" ></i>
          </el-tooltip>
        </el-popover>

        <el-tooltip transition="el-zoom-in-center" class="item" effect="dark" content="定位" placement="right">
          <i class="btn el-icon-map-location" ></i>
        </el-tooltip>

        <el-popover  placement="right-start" width="100" trigger="click" v-model="isShow2">
            <div v-for="item in product" :key="item.productId" class="product flex aic" @click="addDevice(item)"><img :src="baseUrl+item.imgUrl" alt="" >{{item.productName}}</div>
            <i class="btn el-icon-bangzhu" slot="reference"></i>
        </el-popover>

      </div>
      <img class="followPoint" v-show="followPointShow" :src="baseUrl+deviceImgUrl" alt="">
      <!-- 地图工具按钮 -->
      <div class="tool">
        <el-tooltip transition="el-zoom-in-center" class="item" effect="dark" content="尺子" placement="left">
          <i class="btn el-icon-position" id="ruler"></i>
        </el-tooltip>

        <el-tooltip transition="el-zoom-in-center" class="item" effect="dark" content="中心点" placement="left">
          <i class="btn el-icon-aim" id="center"></i>
        </el-tooltip>

        <el-tooltip transition="el-zoom-in-center" class="item" effect="dark" content="全屏" placement="left">
          <i class="btn el-icon-full-screen" @click="click"></i>
        </el-tooltip>

        <el-tooltip transition="el-zoom-in-center" class="item" effect="dark" content="地图放大" placement="left">
          <i class="btn el-icon-plus" id="plus"></i>
        </el-tooltip>

        <el-tooltip transition="el-zoom-in-center" class="item" effect="dark" content="地图缩小" placement="left">
          <i class="btn el-icon-minus" id="minus"></i>
        </el-tooltip>
      </div>
      <!-- 图层 -->
      <div class="layer">
        <el-tooltip transition="el-zoom-in-center" class="item" effect="dark" content="图层" placement="left">
          <i class="btn el-icon-document-copy" @click="drawer=true"></i>
        </el-tooltip>
      </div>
      <!-- 图层抽屉 -->
      <transition name="el-zoom-in-right">
        <div class="drawer" v-show="drawer">
          <div class="title">
            <div>图层</div>
            <i class="el-icon-close" @click="closeDrawer(1)"></i>
          </div>
          <ul class="controlList">
            <div class="label"><i class="el-icon-menu el_icon"></i>地块</div>
            <li class="control_item" v-for="(item,index) in areaModule" :key="item.label+index">
              <div class="icon"><i class="el_icon" :class="item.label=='地块'?'el-icon-menu':'el-icon-postcard'"></i>{{item.label}}</div>
              <div>
                <el-checkbox v-model="item.show" @change="show(item)"></el-checkbox>
              </div>
            </li>
            <div class="label"><i class="el-icon-printer el_icon"></i>设备</div>
            <li class="control_item" v-for="(item,index) in product" :key="index">
              <div class="icon"><img :src="baseUrl+item.imgUrl" alt="">{{item.productName.length>7?`${item.productName.substring(0,7)}...`:item.productName}}</div>
              <div>
                <el-checkbox v-model="item.show" @change="show(item)"></el-checkbox>
              </div>
            </li>
          </ul>
        </div>
      </transition>

      <!-- 多边形编辑抽屉 -->
      <transition name="el-zoom-in-right">
        <div class="drawer drawer2" v-show="drawer2">
          <div class="title">
            <div>地块编辑</div>
            <i class="el-icon-close" @click="closeDrawer(2)"></i>
          </div>
          <land-form 
            :id="areaId" 
            :path="areaPath" 
            :viewer="viewer"
            @upDataStyle="setStyle"  
            @Refresh="Refresh" 
            :finishEdit="finishEdit" 
            @cancel="closeDrawer(2)">
          </land-form>
        </div>
      </transition>

      <!-- 地块详细信息弹窗 -->
      <el-dialog 
        class="land-info-dialog"
        :title="currentLandInfo.landName" 
        :visible.sync="landInfoDialogVisible"
        width="600px"
        :close-on-click-modal="false"
        append-to-body
        @close="handleLandInfoClose">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="基本信息" name="basic">
            <el-descriptions :column="1" border>
              <el-descriptions-item label="地块名称">
                <i class="el-icon-location-outline"></i>
                {{ currentLandInfo.landName }}
              </el-descriptions-item>
              <el-descriptions-item label="地块类型">
                <el-tag size="small" :type="getLandTypeTag(currentLandInfo.landType)">
                  {{ getLandTypeLabel(currentLandInfo.landType) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="地块面积">
                <i class="el-icon-odometer"></i>
                {{ currentLandInfo.landArea }} 亩
              </el-descriptions-item>
              <el-descriptions-item label="边框颜色" v-if="currentLandInfo.strokeColor">
                <span class="color-dot" :style="{backgroundColor: currentLandInfo.strokeColor}"></span>
                {{ currentLandInfo.strokeColor }}
              </el-descriptions-item>
              <el-descriptions-item label="填充颜色" v-if="currentLandInfo.fillColor">
                <span class="color-dot" :style="{backgroundColor: currentLandInfo.fillColor}"></span>
                {{ currentLandInfo.fillColor }}
              </el-descriptions-item>
              <el-descriptions-item label="备注" v-if="currentLandInfo.remark">
                {{ currentLandInfo.remark }}
              </el-descriptions-item>
              <el-descriptions-item label="创建时间" v-if="currentLandInfo.createTime">
                <i class="el-icon-time"></i>
                {{ currentLandInfo.createTime }}
              </el-descriptions-item>
            </el-descriptions>
          </el-tab-pane>
          
          <el-tab-pane label="附件管理" name="attachment">
            <div class="attachment-list">
              <div v-loading="attachmentLoading">
                <div v-if="attachments.length === 0" class="empty-tip">
                  <i class="el-icon-document"></i>
                  <p>暂无附件</p>
                </div>
                <div v-else>
                  <div v-for="(item, index) in attachments" :key="index" class="attachment-item">
                    <div class="attachment-info">
                      <i class="el-icon-document attachment-icon"></i>
                      <div class="attachment-detail">
                        <div class="attachment-name">{{ item.fileName }}</div>
                        <div class="attachment-meta">
                          <span class="attachment-type">{{ item.fileType }}</span>
                          <span class="attachment-size">{{ formatFileSize(item.fileSize) }}</span>
                          <span class="attachment-time">{{ item.uploadTime }}</span>
                        </div>
                      </div>
                    </div>
                    <div class="attachment-actions">
                      <el-button size="mini" type="primary" plain @click="downloadAttachment(item)">
                        <i class="el-icon-download"></i> 下载
                      </el-button>
                      <el-button size="mini" type="danger" plain @click="deleteAttachment(item)">
                        <i class="el-icon-delete"></i> 删除
                      </el-button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
        <div slot="footer" class="dialog-footer">
          <el-button @click="landInfoDialogVisible = false">关 闭</el-button>
          <el-button type="primary" @click="editCurrentLand">编辑地块</el-button>
        </div>
      </el-dialog>

      <!-- 设备新增编辑 -->
      <transition name="el-zoom-in-right">
        <div class="drawer drawer3" v-show="drawer3">
          <div class="title">
            <div>{{title}}</div>
            <i class="el-icon-close" @click="closeDrawer(3)"></i>
          </div>
          <device-form @close="closeDrawer(3)" ref="deviceForm" :proportion="24" :deviceInfo="form" @success="success" :deviceId="deviceId"></device-form>
        </div>
      </transition>
    </div>
</template>

<script>
import screenfull from 'screenfull';
import {listDevice} from "@/api/iot/device";
import {listProduct} from "@/api/iot/product";
import {listLand,getLand,delLand,addLand,updateLand,} from "@/api/agriculture/land";
import { listAttachmentsByLandId, delAttachment } from "@/api/agriculture/attachment";
import LandForm from "./LandForm"
import DeviceForm from "../../../iot/device/device-form.vue"
import { initViewer, addPolygon, addMarker, enablePolygonDraw, enableRanging, flyTo, fitView, clearAll, destroy, pathToString, Cesium } from '@/utils/cesiumMap'
export default {
  components:{
    LandForm,DeviceForm
  },
  name:"MapArea",
  props:{
    moveTarget:[String,Number]
  },
  data() {
    return {
      baseUrl:process.env.VUE_APP_BASE_API,
      drawer:false,//抽屉控制
      drawer2:false,//抽屉控制
      drawer3:false,
      title:null,
      areaId:null,
      areaPath:null,
      polyEditor:null,//多边形编辑器
      polygonDemo:null,//正在编辑的多边形
      isFullscreen: false,//全屏控制
      type:true,//搜索状态切换
      address:null,//搜索地址
      xValue:null,
      yValue:null,
      place:[],
      isShow:false,
      isShow2:false,
      isWatch:false,
      area:[],//地块数据
      device:[],//设备数据
      product:[],//设备类别
      // 地块覆盖物数组
      overlayGroup:[],
      // 地块和名称数组
      areaModule:[],
      form:{
        productId:null,
        productName:null,
        deviceType:null,
        tenantId:null,
        tenantName:null,
        locationWay:null
      },
      deviceImgUrl:null,
      followPointShow:false,
      marker:[],
      // markerInfo:null,
      pointShow:false,
      deviceId:0,
      pointDemo:null,
      // 地块列表相关
      landListCollapsed: false,
      landSearchKeyword: '',
      currentFocusLandId: null,
      // 地块详细信息弹窗
      landInfoDialogVisible: false,
      currentLandInfo: {},
      // 附件相关
      activeTab: 'basic',
      attachments: [],
      attachmentLoading: false,
      // 地块类型字典
      landTypeDict: {
        '0': '农田',
        '1': '温室',
        '2': '大棚',
        '3': '果园',
        '4': '其他'
      }
    };
  },
  async mounted() {
    //获去地块数据
    let res = await listLand()
    this.area=res.rows
    //获取设备数据
    let res1 = await listDevice()
    this.device=res1.rows.map(item=>{
      return {
        ...item,
        imgUrl:item.imgUrl.split(",").length>1?item.imgUrl.split(",")[1]:item.imgUrl
      }
    })
    //获取设备类别
    let res2 = await listProduct()
    this.product=res2.rows.map(item=>{
      return {
        ...item,
        imgUrl:item.imgUrl.split(",").length>1?item.imgUrl.split(",")[1]:item.imgUrl
      }
    })
    //地图初始化
    this.initMap()
    //全屏插件初始化
    this.init()
  },
  async activated() {
    // 当页面被激活时，重新加载地块数据
    console.log('\n🔄 MapArea 页面被激活，重新加载数据...');
    let res = await listLand()
    console.log('加载到的地块数据:', res.rows);
    console.log('地块数量:', res.rows.length);
    this.area = res.rows
    // 重新创建地块多边形
    if (this.viewer) {
      console.log('清除地图上的所有元素...');
      clearAll(this.viewer)
      console.log('开始重新创建地块多边形...');
      this.createAreaPolygon()
      this.createDevicePoint()
      console.log('✅ 地图刷新完成\n');
    }
  },
  computed: {
    // 过滤后的地块列表
    filteredLandList() {
      if (!this.landSearchKeyword) {
        return this.area;
      }
      return this.area.filter(land => {
        return land.landName && land.landName.toLowerCase().includes(this.landSearchKeyword.toLowerCase());
      });
    }
  },
  watch:{
    // 监听点击左侧列表跳转位置
    moveTarget:{
      handler(value){
        let list = value.split("|")
        if (list[2]==1) {//地块
          this.overlayGroup.forEach(entity=>{
            const props = entity.properties;
            if (props && props.id && props.id.getValue() == list[0]) {
              this.viewer.zoomTo(entity);
            }
          })
        }else{//设备
          this.product.forEach(item=>{
            if (item.devicePointList && item.devicePointList.length>0) {
              item.devicePointList.forEach(entity=>{
                const props = entity.properties;
                if (props && props.id && props.id.getValue() == list[0]) {
                  this.viewer.zoomTo(entity);
                }
              })
            }
          })
        }
      }
    },
    isShow:{
      handler(value){
        if (value) {
          this.address=null
          this.type=true
        }
      }
    }
  },
  methods: {
    // ========== 附件管理方法 ==========
    /** 加载附件列表 */
    loadAttachments(landId) {
      this.attachmentLoading = true;
      listAttachmentsByLandId(landId).then(response => {
        this.attachments = response.data || [];
        console.log('加载到的附件列表:', this.attachments);
        this.attachmentLoading = false;
      }).catch(error => {
        console.error('加载附件失败:', error);
        this.attachmentLoading = false;
        this.$message.error('加载附件失败');
      });
    },
    
    /** 格式化文件大小 */
    formatFileSize(bytes) {
      if (!bytes || bytes === 0) return '0 B';
      const k = 1024;
      const sizes = ['B', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
    },
    
    /** 下载附件 */
    downloadAttachment(attachment) {
      if (!attachment.fileUrl) {
        this.$message.warning('文件地址为空');
        return;
      }
      const url = this.baseUrl + attachment.fileUrl;
      window.open(url, '_blank');
      this.$message.success('开始下载：' + attachment.fileName);
    },
    
    /** 删除附件 */
    deleteAttachment(attachment) {
      if (!attachment.attachmentId) {
        this.$message.warning('附件 ID 为空');
        return;
      }
      
      this.$modal.confirm('是否确认删除附件 "' + attachment.fileName + '"？').then(() => {
        return delAttachment(attachment.attachmentId);
      }).then(() => {
        this.$message.success('删除成功');
        // 重新加载附件列表
        this.loadAttachments(this.currentLandInfo.landId);
      }).catch(() => {
        // 用户取消删除
      });
    },
    
    // ========== 地块列表相关方法 ==========
    /** 切换地块列表折叠状态 */
    toggleLandList() {
      this.landListCollapsed = !this.landListCollapsed;
    },
    
    /** 获取地块类型标签 */
    getLandTypeLabel(type) {
      return this.landTypeDict[type] || '未知';
    },
    
    /** 获取地块类型标签颜色 */
    getLandTypeTag(type) {
      const tagMap = {
        '0': 'success',
        '1': 'warning',
        '2': 'primary',
        '3': 'danger',
        '4': 'info'
      };
      return tagMap[type] || '';
    },
    
    /** 聚焦到指定地块 */
    async focusLand(land) {
      this.currentFocusLandId = land.landId;
      
      // 查找对应的 entity
      const entity = this.overlayGroup.find(e => {
        const props = e.properties;
        return props && props.id && props.id.getValue() === land.landId;
      });
      
      if (entity) {
        // 飞到地块位置并缩放
        await this.viewer.zoomTo(entity);
        
        // 高亮显示（可选）
        this.$message.success(`已定位到：${land.landName}`);
      }
    },
    
    /** 显示地块详细信息 */
    async showLandInfo(landId) {
      console.log('===== 显示地块信息 =====');
      console.log('地块 ID:', landId);
      console.log('当前弹窗状态:', this.landInfoDialogVisible);
      
      try {
        const response = await getLand(landId);
        this.currentLandInfo = response.data;
        console.log('获取到的地块信息:', this.currentLandInfo);
        
        // 重置标签页和附件列表
        this.activeTab = 'basic';
        this.attachments = [];
        
        // 加载附件列表
        this.loadAttachments(landId);
        
        this.landInfoDialogVisible = true;
        console.log('弹窗已打开');
      } catch (error) {
        console.error('获取地块信息失败:', error);
        this.$message.error('获取地块信息失败');
      }
    },
    
    /** 编辑当前选中的地块 */
    editCurrentLand() {
      this.landInfoDialogVisible = false;
      this.areaId = this.currentLandInfo.landId;
      this.drawer2 = true;
      
      // 如果有 landPath，解析并启动编辑
      if (this.currentLandInfo.landPath) {
        this.areaPath = this.currentLandInfo.landPath;
      }
      
      // 启动多边形绘制工具
      if (this._polyDrawTool) { this._polyDrawTool.stop(); }
      this._polyDrawTool = enablePolygonDraw(this.viewer, (positions) => {
        if (positions && positions.length >= 3) {
          this.areaPath = pathToString(positions);
        }
      });
    },
    
    /** 地块信息弹窗关闭处理 */
    handleLandInfoClose() {
      console.log('地块信息弹窗已关闭');
      this.currentLandInfo = {};
    },
    
    // ========== 地图初始化方法 ==========
    /** 初始化 map */
    async initMap() {
      this.viewer = initViewer("indexMap");

      /* 尺子 */
      this.rangingTool = null;
      document.getElementById('ruler').onclick = () => {
        if (this.rangingTool) { this.rangingTool.stop(); }
        this.rangingTool = enableRanging(this.viewer, (distance) => {
          this.$message.info('距离: ' + (distance > 1000 ? (distance/1000).toFixed(2) + ' km' : distance.toFixed(2) + ' m'));
        });
      }
      /* 飞到中心点 */
      document.getElementById('center').onclick = () => {
        flyTo(this.viewer, 120.15066, 33.349802, 1500);
      }

      /* 地图缩放 */
      document.getElementById('plus').onclick = () => {
        this.viewer.camera.zoomIn(this.viewer.camera.positionCartographic.height * 0.3);
      }
      document.getElementById('minus').onclick = () => {
        this.viewer.camera.zoomOut(this.viewer.camera.positionCartographic.height * 0.3);
      }

      // 双击事件处理器
      this._dblClickHandler = new Cesium.ScreenSpaceEventHandler(this.viewer.canvas);
      this._dblClickHandler.setInputAction((click) => {
        const picked = this.viewer.scene.pick(click.position);
        if (Cesium.defined(picked) && picked.id) {
          const entity = picked.id;
          const props = entity.properties;
          if (props && props.type && props.type.getValue() === 'device') {
            // Device double click
            const deviceId = props.id ? props.id.getValue() : null;
            if ((this.drawer2 || this.drawer3) && this.deviceId != deviceId) {
              this.$message({ message: '请先关闭编辑模式!', type: 'warning' });
            } else if (this.drawer3 && this.deviceId == deviceId) {
              this.$message({ message: '当前设备正在编辑!', type: 'warning' });
            } else {
              this.pointDemo = entity;
              const imgUrl = props.imgUrl ? props.imgUrl.getValue() : '';
              this.editDevice({ title: entity.name || '', imgUrl: imgUrl, extData: { deviceId: deviceId } });
            }
          } else if (entity.polygon) {
            // Land polygon double click
            const landId = props && props.id ? props.id.getValue() : null;
            if ((this.drawer2 || this.drawer3) && this.areaId != landId) {
              this.$message({ message: '请先关闭编辑模式!', type: 'warning' });
            } else if (this.drawer2 && this.areaId == landId) {
              this.$message({ message: '当前地块正在编辑!', type: 'warning' });
            } else {
              this.areaId = landId;
              this.drawer2 = true;
              this.polygonDemo = entity;
              // Start polygon draw editing
              if (this._polyDrawTool) { this._polyDrawTool.stop(); }
              this._polyDrawTool = enablePolygonDraw(this.viewer, (positions) => {
                if (positions && positions.length >= 3) {
                  this.areaPath = pathToString(positions);
                }
              });
            }
          }
        }
      }, Cesium.ScreenSpaceEventType.LEFT_DOUBLE_CLICK);
      
      // 右键点击显示地块信息
      this._rightClickHandler = new Cesium.ScreenSpaceEventHandler(this.viewer.canvas);
      this._rightClickHandler.setInputAction((click) => {
        const picked = this.viewer.scene.pick(click.position);
        if (Cesium.defined(picked) && picked.id) {
          const entity = picked.id;
          const props = entity.properties;
          // 检查是否是地块多边形
          if (entity.polygon) {
            const landId = props && props.id ? props.id.getValue() : null;
            if (landId) {
              // 显示地块信息
              this.showLandInfo(landId);
            }
          }
        }
      }, Cesium.ScreenSpaceEventType.RIGHT_CLICK);

      // Click handler for adding devices
      this._clickHandler = new Cesium.ScreenSpaceEventHandler(this.viewer.canvas);

      this.createAreaPolygon()
      this.createDevicePoint()
    },
    addDevice(item){
      if (this.drawer3==true) {
        this.$message({ message: '当前正在添加设备选点!', type: 'warning' });
      }else{
        this.deviceId=0
        this._enableClickAddDevice = true;
        this._clickHandler.setInputAction((click) => {
          if (!this._enableClickAddDevice) return;
          const cartesian = this.viewer.scene.pickPosition(click.position) ||
            this.viewer.scene.globe.pick(this.viewer.camera.getPickRay(click.position), this.viewer.scene);
          if (!cartesian) return;
          const carto = Cesium.Cartographic.fromCartesian(cartesian);
          const lng = Cesium.Math.toDegrees(carto.longitude);
          const lat = Cesium.Math.toDegrees(carto.latitude);
          this.setPoint(lng, lat);
        }, Cesium.ScreenSpaceEventType.LEFT_CLICK);
        this.followPointShow=true
        this.title=item.productName
        this.isShow2=false
        this.pointShow=true
        this.form.productId = item.productId;
        this.form.productName = item.productName;
        this.form.deviceType = item.deviceType;
        this.form.tenantId = item.tenantId;
        this.form.tenantName = item.tenantName;
        this.form.locationWay = 3;

        this.deviceImgUrl=item.imgUrl

        this.container = this.$el.querySelector('.indexMap');
        this.container.addEventListener('mousemove', e => {
            let rect = this.container.getBoundingClientRect();
            let mouseX = e.clientX - rect.left - 10;
            let mouseY = e.clientY - rect.top - 22;
            this.$el.querySelector('.followPoint').style.left = mouseX+'px'
            this.$el.querySelector('.followPoint').style.top =mouseY+'px'
        });
        this.$refs.deviceForm.reset()
      }
    },
    //地图点击事件
    editDevice(data){
      if (this.drawer3==true) {
        this.$message({ message: '当前正在添加设备选点!', type: 'warning' });
      }else{
        this.deviceId=data.extData.deviceId
        this._enableClickEditDevice = true;
        this._clickHandler.setInputAction((click) => {
          if (!this._enableClickEditDevice) return;
          const cartesian = this.viewer.scene.pickPosition(click.position) ||
            this.viewer.scene.globe.pick(this.viewer.camera.getPickRay(click.position), this.viewer.scene);
          if (!cartesian) return;
          const carto = Cesium.Cartographic.fromCartesian(cartesian);
          const lng = Cesium.Math.toDegrees(carto.longitude);
          const lat = Cesium.Math.toDegrees(carto.latitude);
          this.editPoint(lng, lat);
        }, Cesium.ScreenSpaceEventType.LEFT_CLICK);
        this.followPointShow=true
        this.title=data.title
        this.isShow2=false
        this.pointShow=true
        this.deviceImgUrl=data.imgUrl
        this.container = this.$el.querySelector('.indexMap');
        this.container.addEventListener('mousemove', e => {
            let rect = this.container.getBoundingClientRect();
            let mouseX = e.clientX - rect.left - 10;
            let mouseY = e.clientY - rect.top - 22;
            this.$el.querySelector('.followPoint').style.left = mouseX+'px'
            this.$el.querySelector('.followPoint').style.top =mouseY+'px'
        });
        this.drawer3=true
      }
    },
    setPoint(lng, lat){
      // Remove previous temp markers
      this.marker.forEach(m => this.viewer.entities.remove(m));
      this.marker = [];
      let point = addMarker(this.viewer, lng, lat, {
        icon: this.baseUrl + this.deviceImgUrl,
        width: 20,
        height: 20
      });
      this.marker.push(point);
      this.$set(this.form, "coordinate", lng + "," + lat);
      this.drawer3 = true;
    },
    editPoint(lng, lat){
      if (this.pointDemo) {
        this.pointDemo.position = Cesium.Cartesian3.fromDegrees(lng, lat);
      }
      this.$set(this.form, "coordinate", lng + "," + lat);
    },
    success(){
      this.drawer3=false
      this.followPointShow=false
      this._enableClickAddDevice = false;
      this._enableClickEditDevice = false;
      this._clickHandler.removeInputAction(Cesium.ScreenSpaceEventType.LEFT_CLICK);
      this.Refresh()
      this.$emit("refreshList")
    },
    /* 创建地块 */
    createAreaPolygon(){
      console.log('===== 开始创建地块多边形 =====');
      console.log('地块数据:', this.area);
      console.log('地块数量:', this.area.length);
      
      this.overlayGroup = []
      this.areaModule = []
      this._landEntities = [];
      this._labelEntities = [];
      let successCount = 0;
      let failCount = 0;
      
      this.area.forEach((item, index) => {
        console.log(`\n处理第 ${index + 1} 个地块:`);
        console.log('地块名称:', item.landName);
        console.log('地块 ID:', item.landId);
        console.log('地块路径:', item.landPath);
        console.log('填充颜色:', item.fillColor);
        console.log('边框颜色:', item.strokeColor);
        
        if (item.landPath) {
          // 路径字符串已经是分号分隔的格式，不需要转换
          let pathStr = item.landPath;
          console.log('路径字符串:', pathStr);
          
          let entity = addPolygon(this.viewer, pathStr, {
            fillColor: item.fillColor,
            fillOpacity: item.fillOpacity,
            strokeColor: item.strokeColor,
            strokeOpacity: item.strokeOpacity,
          }, { name: item.landName, id: item.landId });
          
          if (entity) {
            console.log('✅ 地块绘制成功:', item.landName);
            this.overlayGroup.push(entity);
            this._landEntities.push(entity);
            successCount++;
          } else {
            console.log('❌ addPolygon 返回 null:', item.landName);
            failCount++;
          }
        } else {
          console.log('⚠️ 地块没有 landPath，跳过:', item.landName);
          failCount++;
        }
      });
      
      console.log('\n===== 地块创建完成 =====');
      console.log('成功:', successCount, '个');
      console.log('失败:', failCount, '个');
      console.log('========================\n');

      this.areaModule.push({
        label:"地块",
        show:true,
        entities: this._landEntities
      })
      this.areaModule.push({
        label:"名称",
        show:true,
        entities: this._labelEntities
      })

      this.isWatch=true
    },
    /* 创建设备marker点 */
    createDevicePoint(){
      this.product.forEach(product=>{
        this.$set(product,"children",[])
        this.$set(product,"devicePointList",[])
        this.$set(product,"show",true)
        this.device.forEach(device=>{
          if (product.productId==device.productId) {
            product.children.push(device)
          }
        })
      })
      this.product.forEach(item=>{
        if (item.children.length>0) {
          let devicePointList=[]
          item.children.forEach(device=>{
            if (device.longitude && device.latitude) {
              let entity = addMarker(this.viewer, Number(device.longitude), Number(device.latitude), {
                name: device.deviceName,
                icon: this.baseUrl + device.imgUrl,
                id: device.deviceId,
                deviceId: device.deviceId,
                imgUrl: device.imgUrl,
                type: 'device',
                width: 26,
                height: 26
              });
              devicePointList.push(entity);
            }
          })
          item.devicePointList = devicePointList;
        }
      })
    },
    //控制显示隐藏
    show(item){
      const entities = item.entities || item.devicePointList || [];
      entities.forEach(entity => {
        if (entity) entity.show = item.show;
      });
    },
    //地块样式回显
    setStyle(data){
      if (this.polygonDemo && this.polygonDemo.polygon) {
        this.polygonDemo.polygon.material = Cesium.Color.fromCssColorString(data.fillColor || '#67C23A').withAlpha(data.fillOpacity || 0.3);
        this.polygonDemo.polygon.outlineColor = Cesium.Color.fromCssColorString(data.strokeColor || '#409EFF').withAlpha(data.strokeOpacity || 0.8);
      }
    },
    // 关闭抽屉
    closeDrawer(index){
      if (index==1) {
        this.drawer=false
      }else if (index==2){
        this.drawer2=false
        this.areaId=null
        if (this._polyDrawTool) { this._polyDrawTool.stop(); this._polyDrawTool = null; }
        clearAll(this.viewer)
        this.createAreaPolygon()
        this.createDevicePoint()
      }else{
        this.drawer3=false
        this.followPointShow=false
        this._enableClickAddDevice = false;
        this._enableClickEditDevice = false;
        this._clickHandler.removeInputAction(Cesium.ScreenSpaceEventType.LEFT_CLICK);
        clearAll(this.viewer)
        this.createAreaPolygon()
        this.createDevicePoint()
      }
    },
    // 修改完成之后刷新
    async Refresh(){
      //获去地块数据
      let res = await listLand()
      this.area=res.rows
      //获取设备数据
      let res1 = await listDevice()
      this.device=res1.rows.map(item=>{
        return {
          ...item,
          imgUrl:item.imgUrl.split(",").length>1?item.imgUrl.split(",")[1]:item.imgUrl
        }
      })
      //获取设备类别
      let res2 = await listProduct()
      this.product=res2.rows.map(item=>{
        return {
          ...item,
          imgUrl:item.imgUrl.split(",").length>1?item.imgUrl.split(",")[1]:item.imgUrl
        }
      })
      this.$emit("refreshList")
      clearAll(this.viewer)
      this.createAreaPolygon()
      this.createDevicePoint()
    },
    finishEdit(){
      if (this._polyDrawTool) { this._polyDrawTool.stop(); this._polyDrawTool = null; }
      this.drawer2=false
      this.areaId = null
    },
    changeType(){
      this.type=!this.type
      this.address=null
      this.xValue=null
      this.yValue=null
      this.place=[]
    },
    analysis(){
      if (this.xValue && this.yValue) {
        this.place = [`经度: ${this.xValue}, 纬度: ${this.yValue}`];
      }
    },
    goTo(){
      if (this.xValue && this.yValue) {
        flyTo(this.viewer, Number(this.xValue), Number(this.yValue), 1500);
      }
    },
    /** 位置查询处理 - Cesium does not have built-in place search, provide coordinate-based navigation */
    fetchLocationData(queryString, cb) {
      // AMap PlaceSearch is no longer available; provide empty results
      // In production, integrate a geocoding API here (e.g., Nominatim)
      cb([]);
    },
    /** handle select */
    handleSelect(item) {
      if (item && item.lng && item.lat) {
        flyTo(this.viewer, Number(item.lng), Number(item.lat), 1500);
      }
    },
    click() {
      if (!screenfull.isEnabled) {
        this.$message({ message: '你的浏览器不支持全屏', type: 'warning' })
        return false
      }
      screenfull.toggle(this.$refs.myMap)
    },
    change() {
      this.isFullscreen = screenfull.isFullscreen
    },
    init() {
      if (screenfull.isEnabled) {
        screenfull.on('change', this.change)
      }
    },
    destroy() {
      if (screenfull.isEnabled) {
        screenfull.off('change', this.change)
      }
    }
  },
  beforeDestroy() {
    this.destroy()
    if (this._dblClickHandler) { this._dblClickHandler.destroy(); }
    if (this._rightClickHandler) { this._rightClickHandler.destroy(); }
    if (this._clickHandler) { this._clickHandler.destroy(); }
    if (this.rangingTool) { this.rangingTool.stop(); }
    if (this._polyDrawTool) { this._polyDrawTool.stop(); }
    if (this.viewer) { destroy(this.viewer); this.viewer = null; }
  }
};
</script>

<style lang="scss" scoped>
.map_demo{
    height: 100%;
    width: 100%;
    box-sizing: border-box;
    position: relative;
    overflow: hidden;
    .indexMap{
      height: 100%;
      width: 100%;
    }
    .layer{
      position: absolute;
      right: 10px;
      top: 50%;
      transform: translateY(-50%);
      .btn{
        display: inline-block;
        width: 36px;
        height: 36px;
        background: #fff;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 5px;
        &:hover{
          background: #1DA76A;
          color: #fff;
        }
      }
    }
    .operate{
      position: absolute;
      left: 10px;
      top: 10px;
      display: flex;
      flex-direction: column;
      .el-icon-search{
        background: #1DA76A;
        color: #fff;
      }
      .el-icon-map-location{
        background:#FF6C66;
        color: #fff;
      }
      .el-icon-bangzhu{
        background:#756EFF;
        color: #fff;
      }
      .btn{
        display: inline-block;
        width: 40px;
        height: 40px;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 5px;
        margin-bottom: 10px;;
      }
    }
    
    // 地块列表面板样式
    .land-list-panel{
      position: absolute;
      left: 60px;
      top: 10px;
      width: 300px;
      background: #fff;
      border-radius: 8px;
      box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
      z-index: 1000;
      transition: all 0.3s;
      
      &.collapsed{
        width: auto;
      }
      
      .panel-header{
        padding: 12px 16px;
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 8px;
        border-bottom: 1px solid #e6e6e6;
        background: linear-gradient(to right, #f5f7fa, #fff);
        border-radius: 8px 8px 0 0;
        
        &:hover{
          background: linear-gradient(to right, #e6e8eb, #fff);
        }
        
        .toggle-icon{
          font-size: 14px;
          color: #606266;
          transition: transform 0.3s;
        }
        
        .panel-title{
          font-size: 14px;
          font-weight: 600;
          color: #303133;
        }
        
        .land-count{
          margin-left: auto;
          font-size: 12px;
          color: #909399;
          background: #f0f2f5;
          padding: 2px 8px;
          border-radius: 10px;
        }
      }
      
      .panel-body{
        padding: 12px;
        
        .land-search{
          margin-bottom: 12px;
        }
        
        .land-list-scrollbar{
          max-height: 400px;
          
          .land-item{
            padding: 12px;
            margin-bottom: 8px;
            border: 1px solid #e6e6e6;
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.3s;
            display: flex;
            align-items: center;
            justify-content: space-between;
            
            &:hover{
              background: #f5f7fa;
              border-color: #409EFF;
              transform: translateX(4px);
            }
            
            &.active{
              background: #ecf5ff;
              border-color: #409EFF;
            }
            
            .land-info{
              flex: 1;
              
              .land-name{
                font-size: 14px;
                color: #303133;
                margin-bottom: 6px;
                font-weight: 500;
                
                i{
                  margin-right: 6px;
                  color: #67C23A;
                }
              }
              
              .land-meta{
                display: flex;
                gap: 8px;
                font-size: 12px;
                
                .land-type{
                  color: #909399;
                  background: #f0f2f5;
                  padding: 2px 6px;
                  border-radius: 4px;
                }
                
                .land-area{
                  color: #606266;
                }
              }
            }
            
            .arrow-icon{
              font-size: 14px;
              color: #C0C4CC;
              transition: transform 0.3s;
            }
            
            &:hover .arrow-icon{
              transform: translateX(4px);
              color: #409EFF;
            }
          }
          
          .empty-tip{
            text-align: center;
            padding: 40px 20px;
            color: #909399;
            
            i{
              font-size: 48px;
              display: block;
              margin-bottom: 12px;
            }
            
            span{
              font-size: 14px;
            }
          }
        }
      }
    }
    
    // 地块信息弹窗样式
    .land-info-dialog{
      .land-info-content{
        .color-dot{
          display: inline-block;
          width: 16px;
          height: 16px;
          border-radius: 50%;
          border: 1px solid #ddd;
          margin-right: 8px;
          vertical-align: middle;
        }
      }
      
      // 附件列表样式
      .attachment-list {
        min-height: 200px;
        max-height: 400px;
        overflow-y: auto;
        
        .empty-tip {
          text-align: center;
          padding: 40px 0;
          color: #909399;
          
          i {
            font-size: 48px;
            margin-bottom: 10px;
            display: block;
          }
          
          p {
            margin: 0;
            font-size: 14px;
          }
        }
        
        .attachment-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 12px 15px;
          margin-bottom: 8px;
          background: #f5f7fa;
          border-radius: 4px;
          transition: all 0.3s;
          
          &:hover {
            background: #ecf5ff;
            transform: translateX(2px);
          }
          
          .attachment-info {
            display: flex;
            align-items: center;
            flex: 1;
            
            .attachment-icon {
              font-size: 24px;
              color: #409EFF;
              margin-right: 12px;
            }
            
            .attachment-detail {
              flex: 1;
              
              .attachment-name {
                font-size: 14px;
                color: #303133;
                font-weight: 500;
                margin-bottom: 4px;
              }
              
              .attachment-meta {
                font-size: 12px;
                color: #909399;
                display: flex;
                gap: 12px;
                
                .attachment-type {
                  background: #e4e7ed;
                  padding: 2px 6px;
                  border-radius: 2px;
                }
              }
            }
          }
          
          .attachment-actions {
            display: flex;
            gap: 8px;
            
            .el-button {
              padding: 5px 10px;
              font-size: 12px;
            }
          }
        }
      }
    }
    
    .followPoint{
      position: absolute;
      width: 20px;
      height: 20px;
      left: 0;
      top: 0;
    }
    .tool{
      position: absolute;
      right: 10px;
      bottom: 30px;
      display: flex;
      flex-direction: column;
      .el-icon-position{
        border-top-left-radius: 5px;
        border-top-right-radius: 5px;
      }
      .el-icon-full-screen{
        margin-bottom: 20px;
        border-bottom-left-radius: 5px;
        border-bottom-right-radius: 5px;
      }
      .el-icon-plus{
        border-top-left-radius: 5px;
        border-top-right-radius: 5px;
      }
      .el-icon-minus{
        border-bottom-left-radius: 5px;
        border-bottom-right-radius: 5px;
      }
      .btn{
        display: inline-block;
        width: 36px;
        height: 36px;
        background: #fff;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        &:hover{
          background: #eee;
        }
      }
    }

    .el-zoom-in-right-enter-active,
    .el-zoom-in-right-leave-active{
      opacity: 1;
      -webkit-transform: scaleX(1);
      transform: scaleX(1);
      -webkit-transition: opacity 0.3s cubic-bezier(0.23, 1, 0.32, 1),
      -webkit-transform 0.3s cubic-bezier(0.23, 1, 0.32, 1);
      transition: opacity 0.3s cubic-bezier(0.23, 1, 0.32, 1),
      -webkit-transform 0.3s cubic-bezier(0.23, 1, 0.32, 1);
      transition: transform 0.3s cubic-bezier(0.23, 1, 0.32, 1),
      opacity 0.3s cubic-bezier(0.23, 1, 0.32, 1);
      transition: transform 0.3s cubic-bezier(0.23, 1, 0.32, 1),
      opacity 0.3s cubic-bezier(0.23, 1, 0.32, 1),
      -webkit-transform 0.3s cubic-bezier(0.23, 1, 0.32, 1);
      -webkit-transform-origin: center right;
      transform-origin: center right;
    }
    .el-zoom-in-right-enter,
    .el-zoom-in-right-leave-active {
      opacity: 0;
      -webkit-transform: scaleX(0);
      transform: scaleX(0);
    }
    .drawer{
      position: absolute;
      right: 0;
      top: 0;
      height: 100%;
      width:250px;
      background: #fff;
      &.drawer2{
        width: 350px;
        padding:0 10px;
      }
      &.drawer3{
        width: 400px;
        padding:0 10px;
      }
      .title{
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #f0f0f0;
        height: 55px;
        padding: 0 15px;
        font-weight: 500;
        font-size: 18px;
        margin-bottom: 15px;
        .el-icon-close{
          cursor: pointer;
          font-size: 22px;
        }
      }
      .controlList{
        list-style: none;
        padding: 0 20px;
        color: rgb(153, 153, 153);
        font-size: 16px;
        .label{
          margin-bottom: 15px;
          display: flex;
          align-items: center;
          .el_icon{
            margin-right: 10px;
            font-size: 20px;
          }
        }
        .control_item{
          display: flex;
          justify-content: space-between;
          padding-left: 20px;
          margin-bottom: 15px;
          .icon{
            display: flex;
            align-items: center;
            font-size: 15px;
            img{
              width: 24px;
              height: 24px;
              margin-right: 10px;
            }
            .el_icon{
              margin-right: 10px;
              font-size: 20px;
            }
          }
        }
      }
    }
}
.search{
  display: flex;
  align-items: center;
  justify-content: space-between;
  .el-icon-sort{
    font-size: 24px;
    transform: rotate(90deg);
    cursor: pointer;
    color: #1DA76A;
    margin-right:10px;
  }
  .el-autocomplete{
    margin: 0;
  }
  .el-input{
    width: 300px;
    border-color: #1DA76A;
  }
}
.product{
  user-select: none;
  height: 30px;
  cursor: pointer;
  img{
    width: 20px;
    height: 20px;
  }
  &:hover{
    background: #eee;
  }
}
.coordinate{
  .list{
    div{
      height: 30px;
      line-height: 30px;
      padding:0 38px;
      cursor: pointer;
      overflow: hidden;
      white-space: nowrap;
      text-overflow: ellipsis;
      color: #1DA76A;
      margin-top: 10px;
    }
  }
}
</style>
