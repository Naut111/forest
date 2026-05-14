<template>
  <div class="map">
    <el-autocomplete
      style="width: 100%"
      class="mb8"
      v-model="keyword"
      :fetch-suggestions="fetchLocationData"
      placeholder="请输入查询关键字"
      @select="handleSelect"
    >
    <i slot="prefix" class="el-input__icon el-icon-search"></i>
    </el-autocomplete>
    <div id="mapBox" class="map-box" style="width: 100%;"></div>
    <div class="map-tool">
      <el-button type="primary" plain size="mini" :disabled="!!this.polygon" @click="handleCreateBthClick">新建</el-button>
      <el-button type="success" plain size="mini" @click="handleCreateBthClick">编辑</el-button>
      <el-button type="warning" plain size="mini" @click="handleClearBthClick">清除</el-button>
      <el-button type="danger" plain size="mini" @click="handleCloseBthClick">结束</el-button>
    </div>
  </div>
</template>

<script>
import { initViewer, addPolygon, enablePolygonDraw, flyTo, clearAll, destroy, pathToString, Cesium } from '@/utils/cesiumMap'
export default {
  name: "DrawArea",
  props:{
    polygonPath:{
      type:String,
      default:''
    },
    polygonStyle:{
      type:Object,
      default:()=>{
        return{
          fillColor:'#26EB23',
          fillOpacity:0.9,
          strokeColor:'#00D3FC',
          strokeOpacity:0.9,
          strokeWeight:2
        }
      }
    }
  },
  data() {
    return {
      keyword: "",
      searchOverlays:[],
      polygon:null,
      drawTool:null,
      currentPath:null,
    };
  },
  watch:{
    polygonStyle:{
      handler:function(n,o){
        if(this.polygon){
          this.redrawPolygon();
        }
      },
      deep:true
    }
  },
  async mounted() {
    await this.initMap();
    this.initPolygonEditor();
  },
  beforeDestroy() {
    if (this.drawTool) { this.drawTool.stop(); }
    if (this.viewer) { destroy(this.viewer); this.viewer = null; }
  },
  methods: {
    /** 初始化map */
    initMap(){
      this.viewer = initViewer("mapBox");
      flyTo(this.viewer, 120.153106, 33.348826, 1500);
    },
    /** init polygonEditor */
    initPolygonEditor(isData=true){
      if(this.polygonPath && isData){
        let pathStr = this.polygonPath.replace(/\|/g, ';');
        this.currentPath = pathStr.split(';').map(p => p.split(',').map(Number));
        const {fillColor, fillOpacity, strokeColor, strokeOpacity} = this.polygonStyle;
        this.polygon = addPolygon(this.viewer, pathStr, {fillColor, fillOpacity, strokeColor, strokeOpacity}, {name: ''});
      }
    },
    /** 位置查询处理 */
    fetchLocationData(queryString, cb) {
      // Place search not available in Cesium; use coordinate input instead
      cb([]);
    },
    /** handle select */
    handleSelect(item) {
      if (item && item.lng && item.lat) {
        flyTo(this.viewer, Number(item.lng), Number(item.lat), 1500);
      }
    },
    /** handle create/edit button click - start drawing */
    handleCreateBthClick(){
      console.log('===== 点击新建/编辑按钮 =====');
      if (this.drawTool) { this.drawTool.stop(); }
      this.drawTool = enablePolygonDraw(this.viewer, (positions) => {
        this.currentPath = positions;
        console.log('绘制中，点数:', positions.length);
        console.log('当前位置数据:', positions);
        // Redraw the polygon with current style
        this.redrawPolygon();
        const pathStr = pathToString(positions);
        console.log('发送 change-path 事件（绘制中）:', pathStr);
        this.$emit('change-path', pathStr);
      });
    },
    /** handle close button click event - finish editing */
    handleCloseBthClick(){
      console.log('===== 点击结束按钮 =====');
      console.log('currentPath:', this.currentPath);
      console.log('drawTool:', this.drawTool);
      
      // 先从 drawTool 获取最新的 positions
      let finalPath = this.currentPath;
      if (!finalPath && this.drawTool && this.drawTool.getPositions) {
        finalPath = this.drawTool.getPositions();
        console.log('从 drawTool 获取的 positions:', finalPath);
      }
      
      if (this.drawTool) { 
        this.drawTool.stop(); 
        this.drawTool = null; 
      }
      
      if (finalPath && finalPath.length >= 3) {
        const pathStr = pathToString(finalPath);
        console.log('发送 change-path 事件:', pathStr);
        this.$emit('change-path', pathStr);
      } else {
        console.log('路径为空或点数不足 3 个，不发送事件');
        console.log('finalPath:', finalPath);
        console.log('finalPath length:', finalPath ? finalPath.length : 0);
      }
    },
    /** handle clear button click */
    handleClearBthClick(){
      this.clearPolygonEditor();
    },
    /** 清除多边形编辑工具 */
    clearPolygonEditor(){
      if (this.drawTool) { this.drawTool.clear(); this.drawTool = null; }
      this.polygon = null;
      this.currentPath = null;
      clearAll(this.viewer);
    },
    /** 重绘多边形 */
    redrawPolygon(){
      clearAll(this.viewer);
      if (this.currentPath && this.currentPath.length >= 3) {
        const {fillColor, fillOpacity, strokeColor, strokeOpacity} = this.polygonStyle;
        this.polygon = addPolygon(this.viewer, this.currentPath, {fillColor, fillOpacity, strokeColor, strokeOpacity}, {name: ''});
      }
    },
  }
};
</script>
<style lang="scss" scoped>
  .map{
    width:100%;
    height: 500px;
    display: flex;
    flex-direction: column;
    position: relative;
    overflow: hidden;
  }
  .map-box{
    flex:auto;
    min-height: 400px;
  }
  .map-tool{
    display: flex;
    flex-direction: column;
    position: absolute;
    right: 10px;
    bottom: 10px;
    background-color: #fff;
    padding:10px;
    border-radius: 5px;
    z-index: 1000;
  }
  ::v-deep .el-button+.el-button{
    margin:0;
  }
  ::v-deep .el-button+.el-button:nth-child(2){
    margin:5px 0;
  }
  ::v-deep .el-button+.el-button:nth-child(3){
    margin-bottom:5px;
  }
</style>
