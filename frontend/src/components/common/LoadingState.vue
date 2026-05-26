<template>
  <div class="loading-state" v-loading="true" :element-loading-text="text">
    <div style="height: 120px"></div>
  </div>
</template>

<script setup>
defineProps({
  text: { type: String, default: '加载中...' },
})
</script>

<style scoped>
.loading-state {
  padding: 40px;
  text-align: center;
}
</style>
