<template>
  <el-tag :type="tagType" size="small">
    P{{ priority }}
  </el-tag>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  priority: { type: Number, required: true },
})

const tagType = computed(() => {
  const map = { 5: 'danger', 4: 'warning', 3: 'info', 2: 'success', 1: '' }
  return map[props.priority] || 'info'
})
</script>
