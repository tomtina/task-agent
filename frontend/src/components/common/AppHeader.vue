<template>
  <el-header class="app-header">
    <div class="header-left">
      <h1 class="app-title">AI 任务助手</h1>
    </div>
    <el-menu
      :default-active="activeRoute"
      mode="horizontal"
      router
      class="header-menu"
    >
      <el-menu-item index="/chat">
        <el-icon><ChatDotRound /></el-icon>
        <span>对话</span>
      </el-menu-item>
      <el-menu-item index="/kanban">
        <el-icon><Grid /></el-icon>
        <span>看板</span>
      </el-menu-item>
      <el-menu-item index="/schedule">
        <el-icon><Calendar /></el-icon>
        <span>日程</span>
      </el-menu-item>
      <el-menu-item index="/review">
        <el-icon><DataAnalysis /></el-icon>
        <span>复盘</span>
      </el-menu-item>
      <el-menu-item index="/settings">
        <el-icon><Setting /></el-icon>
        <span>设置</span>
      </el-menu-item>
    </el-menu>
  </el-header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeRoute = computed(() => route.path)
</script>

<style scoped>
.app-header {
  display: flex;
  align-items: center;
  background: #fff;
  border-bottom: 1px solid #e4e7ed;
  padding: 0 20px;
  height: 56px;
}

.header-left {
  margin-right: 24px;
}

.app-title {
  font-size: 18px;
  font-weight: 700;
  color: #409eff;
  white-space: nowrap;
}

.header-menu {
  border-bottom: none !important;
  flex: 1;
}
</style>
