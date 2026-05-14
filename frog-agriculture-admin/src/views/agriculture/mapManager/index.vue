<template>
  <div class="app-container" style="padding:0;height:calc(100vh - 84px)">
    <map-area />
  </div>
</template>

<script>
import MapArea from '@/views/agriculture/components/MapArea'

export default {
  name: 'MapManager',
  components: { MapArea }
}
</script>
