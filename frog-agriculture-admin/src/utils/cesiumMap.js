/**
 * Cesium 地图工具模块
 * 封装 Cesium 常用操作，替代 AMap
 */
import * as Cesium from 'cesium/Cesium'
import 'cesium/../Build/Cesium/Widgets/widgets.css'

// 设置 Ion Token
Cesium.Ion.defaultAccessToken = process.env.VUE_APP_CESIUM_TOKEN || 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJqdGkiOiJmZWNmMTA2NS05Mzg5LTQxYWYtYmRiMi01MDUyNGViMTIzYmEiLCJpZCI6MjQ0MzcwLCJpYXQiOjE3MjczNjQ0NDh9.0qgzMKcBuOmbEdh1bqcgeJZQlCyJZYZJPg6JJ3IR7hg'

/**
 * 初始化 Cesium Viewer
 * @param {string|HTMLElement} container - 容器ID或DOM元素
 * @param {Object} options - 配置选项
 * @returns {Cesium.Viewer}
 */
export function initViewer(container, options = {}) {
  const viewer = new Cesium.Viewer(container, {
    baseLayer: new Cesium.ImageryLayer(
      new Cesium.UrlTemplateImageryProvider({
        url: 'https://mt1.google.com/vt/lyrs=y&hl=zh-CN&x={x}&y={y}&z={z}',
        maximumLevel: 18,
      })
    ),
    terrainProvider: Cesium.createWorldTerrain(),
    animation: false,
    timeline: false,
    baseLayerPicker: false,
    geocoder: false,
    homeButton: false,
    sceneModePicker: false,
    navigationHelpButton: false,
    fullscreenButton: false,
    infoBox: false,
    selectionIndicator: false,
    shadows: false,
    ...options
  })

  // 隐藏 Cesium 水印
  const credit = viewer.cesiumWidget.creditContainer
  if (credit) credit.style.display = 'none'

  return viewer
}

/**
 * 飞行到指定位置
 */
export function flyTo(viewer, lng, lat, height = 1500, duration = 1.5) {
  viewer.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(lng, lat, height),
    orientation: {
      heading: Cesium.Math.toRadians(0),
      pitch: Cesium.Math.toRadians(-45),
      roll: 0
    },
    duration
  })
}

/**
 * 添加多边形 (地块)
 * @param {Cesium.Viewer} viewer
 * @param {Array} path - [[lng, lat], [lng, lat], ...] 或 "lng,lat;lng,lat;..." 字符串
 * @param {Object} style - { strokeColor, strokeOpacity, fillColor, fillOpacity }
 * @param {Object} properties - 附加属性 { name, id, ... }
 * @returns {Cesium.Entity}
 */
export function addPolygon(viewer, path, style = {}, properties = {}) {
  const positions = parsePath(path)
  if (!positions || positions.length < 3) return null

  const entity = viewer.entities.add({
    name: properties.name || '',
    polygon: {
      hierarchy: Cesium.Cartesian3.fromDegreesArray(positions.flat()),
      material: Cesium.Color.fromCssColorString(style.fillColor || '#67C23A').withAlpha(style.fillOpacity || 0.3),
      outline: true,
      outlineColor: Cesium.Color.fromCssColorString(style.strokeColor || '#409EFF').withAlpha(style.strokeOpacity || 0.8),
      outlineWidth: 2,
      heightReference: Cesium.HeightReference.CLAMP_TO_GROUND,
    },
    properties: properties
  })

  // 添加地块名称标签
  if (properties.name) {
    const center = getPolygonCenter(positions)
    viewer.entities.add({
      position: Cesium.Cartesian3.fromDegrees(center[0], center[1]),
      label: {
        text: properties.name,
        font: '14px sans-serif',
        fillColor: Cesium.Color.WHITE,
        outlineColor: Cesium.Color.BLACK,
        outlineWidth: 2,
        style: Cesium.LabelStyle.FILL_AND_OUTLINE,
        verticalOrigin: Cesium.VerticalOrigin.CENTER,
        horizontalOrigin: Cesium.HorizontalOrigin.CENTER,
        heightReference: Cesium.HeightReference.CLAMP_TO_GROUND,
        disableDepthTestDistance: Number.POSITIVE_INFINITY,
      },
      properties: { parentId: properties.id, type: 'label' }
    })
  }

  return entity
}

/**
 * 添加标记点 (设备)
 * @param {Cesium.Viewer} viewer
 * @param {number} lng
 * @param {number} lat
 * @param {Object} options - { name, icon, id, ... }
 * @returns {Cesium.Entity}
 */
export function addMarker(viewer, lng, lat, options = {}) {
  // 如果没有图标或图标路径无效，用一个内联 SVG 作为默认图标
  const defaultIcon = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"><circle cx="16" cy="12" r="10" fill="#409EFF"/><rect x="8" y="24" width="16" height="4" rx="2" fill="#409EFF" opacity="0.6"/></svg>')
  const iconUrl = options.icon || defaultIcon
  return viewer.entities.add({
    position: Cesium.Cartesian3.fromDegrees(lng, lat),
    billboard: {
      image: iconUrl,
      width: options.width || 32,
      height: options.height || 32,
      verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
      heightReference: Cesium.HeightReference.CLAMP_TO_GROUND,
      disableDepthTestDistance: Number.POSITIVE_INFINITY,
    },
    label: options.name ? {
      text: options.name,
      font: '12px sans-serif',
      fillColor: Cesium.Color.WHITE,
      outlineColor: Cesium.Color.BLACK,
      outlineWidth: 1,
      style: Cesium.LabelStyle.FILL_AND_OUTLINE,
      verticalOrigin: Cesium.VerticalOrigin.TOP,
      pixelOffset: new Cesium.Cartesian2(0, 8),
      heightReference: Cesium.HeightReference.CLAMP_TO_GROUND,
      disableDepthTestDistance: Number.POSITIVE_INFINITY,
    } : undefined,
    properties: { id: options.id, type: 'device', ...options }
  })
}

/**
 * 多边形绘制工具
 * @param {Cesium.Viewer} viewer
 * @param {Function} onComplete - 完成回调, 参数为 [[lng, lat], ...]
 * @returns {{ stop: Function, clear: Function }}
 */
export function enablePolygonDraw(viewer, onComplete) {
  const handler = new Cesium.ScreenSpaceEventHandler(viewer.canvas)
  const positions = []
  const tempEntities = []

  // 点击添加顶点
  handler.setInputAction((click) => {
    const cartesian = viewer.scene.pickPosition(click.position)
    if (!cartesian) return

    const cartographic = Cesium.Cartographic.fromCartesian(cartesian)
    const lng = Cesium.Math.toDegrees(cartographic.longitude)
    const lat = Cesium.Math.toDegrees(cartographic.latitude)
    positions.push([lng, lat])

    // 添加顶点标记
    tempEntities.push(viewer.entities.add({
      position: cartesian,
      point: {
        pixelSize: 8,
        color: Cesium.Color.fromCssColorString('#409EFF'),
        outlineColor: Cesium.Color.WHITE,
        outlineWidth: 2,
        heightReference: Cesium.HeightReference.CLAMP_TO_GROUND,
        disableDepthTestDistance: Number.POSITIVE_INFINITY,
      }
    }))

    // 超过2个点，显示临时多边形
    if (positions.length >= 3) {
      // 移除旧的临时多边形
      const oldPoly = tempEntities.find(e => e._tempPolygon)
      if (oldPoly) {
        viewer.entities.remove(oldPoly)
        tempEntities.splice(tempEntities.indexOf(oldPoly), 1)
      }
      const poly = viewer.entities.add({
        polygon: {
          hierarchy: Cesium.Cartesian3.fromDegreesArray(positions.flat()),
          material: Cesium.Color.fromCssColorString('#409EFF').withAlpha(0.2),
          outline: true,
          outlineColor: Cesium.Color.fromCssColorString('#409EFF'),
          heightReference: Cesium.HeightReference.CLAMP_TO_GROUND,
        }
      })
      poly._tempPolygon = true
      tempEntities.push(poly)
    }
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK)

  // 右键完成绘制
  handler.setInputAction(() => {
    if (positions.length >= 3) {
      onComplete && onComplete([...positions])
    }
    stop()
  }, Cesium.ScreenSpaceEventType.RIGHT_CLICK)

  function stop() {
    handler.destroy()
    tempEntities.forEach(e => viewer.entities.remove(e))
    tempEntities.length = 0
  }

  function clear() {
    positions.length = 0
    stop()
  }

  function getPositions() {
    return [...positions]
  }

  return { stop, clear, getPositions }
}

/**
 * 点选工具 — 点击地图选坐标
 * @param {Cesium.Viewer} viewer
 * @param {Function} onPick - 回调 (lng, lat)
 * @returns {{ stop: Function }}
 */
export function enablePointPick(viewer, onPick) {
  const handler = new Cesium.ScreenSpaceEventHandler(viewer.canvas)
  let marker = null

  handler.setInputAction((click) => {
    const cartesian = viewer.scene.pickPosition(click.position)
    if (!cartesian) {
      // fallback: pick on ellipsoid
      const ray = viewer.camera.getPickRay(click.position)
      const earth = viewer.scene.globe.pick(ray, viewer.scene)
      if (!earth) return
      const carto = Cesium.Cartographic.fromCartesian(earth)
      const lng = Cesium.Math.toDegrees(carto.longitude)
      const lat = Cesium.Math.toDegrees(carto.latitude)
      updateMarker(lng, lat, earth)
      onPick && onPick(lng, lat)
      return
    }
    const carto = Cesium.Cartographic.fromCartesian(cartesian)
    const lng = Cesium.Math.toDegrees(carto.longitude)
    const lat = Cesium.Math.toDegrees(carto.latitude)
    updateMarker(lng, lat, cartesian)
    onPick && onPick(lng, lat)
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK)

  function updateMarker(lng, lat, cartesian) {
    if (marker) viewer.entities.remove(marker)
    marker = viewer.entities.add({
      position: cartesian,
      billboard: {
        image: '/static/images/device-marker.png',
        width: 32,
        height: 32,
        verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
        heightReference: Cesium.HeightReference.CLAMP_TO_GROUND,
      }
    })
  }

  function stop() {
    handler.destroy()
    if (marker) viewer.entities.remove(marker)
  }

  return { stop }
}

/**
 * 测距工具
 */
export function enableRanging(viewer, onResult) {
  const handler = new Cesium.ScreenSpaceEventHandler(viewer.canvas)
  let startPos = null
  let line = null

  handler.setInputAction((click) => {
    const cartesian = viewer.scene.pickPosition(click.position) ||
      viewer.scene.globe.pick(viewer.camera.getPickRay(click.position), viewer.scene)
    if (!cartesian) return

    if (!startPos) {
      startPos = cartesian
    } else {
      const distance = Cesium.Cartesian3.distance(startPos, cartesian)
      if (line) viewer.entities.remove(line)
      line = viewer.entities.add({
        polyline: {
          positions: [startPos, cartesian],
          width: 3,
          material: Cesium.Color.YELLOW,
          clampToGround: true,
        }
      })
      onResult && onResult(distance)
      startPos = null
    }
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK)

  function stop() {
    handler.destroy()
    if (line) viewer.entities.remove(line)
  }

  return { stop }
}

/**
 * 让视角适应所有实体
 */
export function fitView(viewer) {
  viewer.zoomTo(viewer.entities)
}

/**
 * 清除所有实体
 */
export function clearAll(viewer) {
  viewer.entities.removeAll()
}

/**
 * 销毁 Viewer
 */
export function destroy(viewer) {
  if (viewer && !viewer.isDestroyed()) {
    viewer.destroy()
  }
}

// ========== 工具函数 ==========

/**
 * 解析地块路径
 * 支持格式: [[lng, lat], ...] 或 "lng,lat;lng,lat;..." 或 AMap 格式
 */
function parsePath(path) {
  if (!path) return null
  if (typeof path === 'string') {
    // "lng,lat;lng,lat;..." 格式
    return path.split(';').filter(s => s.trim()).map(p => {
      const [lng, lat] = p.trim().split(',').map(Number)
      return [lng, lat]
    }).filter(p => !isNaN(p[0]) && !isNaN(p[1]))
  }
  if (Array.isArray(path)) {
    return path.map(p => {
      if (Array.isArray(p)) return [Number(p[0]), Number(p[1])]
      if (p.lng !== undefined) return [Number(p.lng), Number(p.lat)]
      return null
    }).filter(Boolean)
  }
  return null
}

/**
 * 计算多边形中心点
 */
function getPolygonCenter(positions) {
  let sumLng = 0, sumLat = 0
  positions.forEach(([lng, lat]) => { sumLng += lng; sumLat += lat })
  return [sumLng / positions.length, sumLat / positions.length]
}

/**
 * 将 positions 数组转为 "lng,lat;lng,lat;..." 字符串（存数据库）
 */
export function pathToString(positions) {
  return positions.map(([lng, lat]) => `${lng},${lat}`).join(';')
}

/**
 * Cesium 引用，方便组件内使用
 */
export { Cesium }

export default {
  Cesium,
  initViewer,
  flyTo,
  addPolygon,
  addMarker,
  enablePolygonDraw,
  enablePointPick,
  enableRanging,
  fitView,
  clearAll,
  destroy,
  pathToString,
}
