<template>
    <div class="map_demo" ref="myMap">
        <el-input readonly @click.native="disabled?null:initMap()" :value="value" :disabled="disabled" style="width:100%" prefix-icon="el-icon-location-information" placeholder="请选择坐标"></el-input>
        <el-dialog title="位置选择" v-show="visible" :visible="true" width="800px" :close-on-click-modal="false" :modal="false" @close="visible=false;pointShow=false">
            <div class="boxCon">
                <div id="indexMap" class="indexMap"></div>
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
                        <i class="btn el-icon-map-location" @click="adding"></i>
                    </el-tooltip>
                </div>
                <div class="edit" v-show="pointShow">
                    <el-button @click="pointShow=false">取消</el-button>
                    <el-button type="primary" @click="confirm">确认</el-button>
                </div>
                <img class="point" v-show="pointShow" :src="require('@/assets/images/point.svg')" alt="">
            </div>
        </el-dialog>
    </div>
</template>

<script>
import { initViewer, addPolygon, addMarker, enablePointPick, flyTo, clearAll, destroy, Cesium } from '@/utils/cesiumMap'
import {listLand} from "@/api/agriculture/land";

export default {
  name:"PointSelect",
  props:{
    value:{
        default:null,
        type:String
    },
    disabled:{
      default:false,
      type:Boolean
    },
  },
  data() {
    return {
      areaId:null,
      type:true,
      address:null,
      xValue:null,
      yValue:null,
      place:[],
      isShow:false,
      area:[],
      overlayGroup:[],
      areaModule:[],
      visible:false,
      pointShow:false,
      container:null,
      marker:[],
      markerInfo:null,
      pickTool:null,
    }
  },
  watch:{
    isShow:{
      handler(value){
        if (value) {
          this.address=null
          this.type=true
        }
      }
    }
  },
  beforeDestroy() {
    if (this.pickTool) { this.pickTool.stop(); }
    if (this.viewer) { destroy(this.viewer); this.viewer = null; }
  },
  methods: {
    /** 初始化map */
    async initMap() {
      this.visible = true;
      // Wait for DOM to render the dialog
      this.$nextTick(async () => {
        this.viewer = initViewer("indexMap");
        flyTo(this.viewer, 120.15066, 33.349802, 1500);

        let res = await listLand();
        this.area = res.rows;
        this.createAreaPolygon();

        if (this.value) {
          let parts = this.value.split(",");
          let lng = Number(parts[0]);
          let lat = Number(parts[1]);
          this.setPoint(lng, lat);
        }

        // Enable point picking
        this.pickTool = enablePointPick(this.viewer, (lng, lat) => {
          this.setPoint(lng, lat);
        });
      });
    },
    /* 创建地块 */
    createAreaPolygon(){
      this.overlayGroup = []
      this.areaModule = []
      this.area.forEach(item => {
        if (item.landPath) {
          let pathStr = item.landPath.replace(/\|/g, ';');
          let entity = addPolygon(this.viewer, pathStr, {
            fillColor: item.fillColor,
            fillOpacity: item.fillOpacity,
            strokeColor: item.strokeColor,
            strokeOpacity: item.strokeOpacity,
          }, { name: item.landName, id: item.landId });
          if (entity) this.overlayGroup.push(entity);
        }
      });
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
    /** 位置查询处理 */
    fetchLocationData(queryString, cb) {
      cb([]);
    },
    /** handle select */
    handleSelect(item) {
      if (item && item.lng && item.lat) {
        flyTo(this.viewer, Number(item.lng), Number(item.lat), 1500);
      }
    },
    adding(){
        this.pointShow=true
        this.container = this.$el.querySelector('.indexMap');
        this.container.addEventListener('mousemove', e => {
            let rect = this.container.getBoundingClientRect();
            let mouseX = e.clientX - rect.left - 10;
            let mouseY = e.clientY - rect.top - 22;
            this.$el.querySelector('.point').style.left = mouseX+'px'
            this.$el.querySelector('.point').style.top =mouseY+'px'
        });
    },
    setPoint(lng, lat){
        // Remove previous markers
        this.marker.forEach(m => { if (this.viewer) this.viewer.entities.remove(m); });
        this.marker = [];
        let entity = addMarker(this.viewer, lng, lat, {
          icon: require('@/assets/images/point.svg'),
          width: 20,
          height: 20
        });
        this.marker.push(entity);
        this.markerInfo = lng + "," + lat;
    },
    confirm(){
        this.$emit("input",this.markerInfo)
        this.pointShow=false
        this.visible=false
        if (this.pickTool) { this.pickTool.stop(); this.pickTool = null; }
    }
  }
};
</script>

<style lang="scss" scoped>
.map_demo{
    .boxCon{
        position: relative;
        .indexMap{
            height: 500px;
            width: 100%;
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
        .edit{
            position: absolute;
            bottom: 10px;
            right: 10px;
        }
        .point{
            position: absolute;
            width: 20px;
            height: 20px;
            left: 0;
            top: 0;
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
