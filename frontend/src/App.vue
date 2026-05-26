<template>
  <div id="app-container">
    <AppHeader />
    <main class="app-main">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import AppHeader from './components/common/AppHeader.vue'
</script>

<style scoped>
#app-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}
.app-main {
  flex: 1;
  overflow: hidden;
}
</style>
