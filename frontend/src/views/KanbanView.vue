<template>
  <div>
    <div class="page-header">
      <h2>任务看板</h2>
      <el-button type="primary" @click="openNewDialog">
        <el-icon><Plus /></el-icon> 新建任务
      </el-button>
    </div>

    <div style="margin-bottom: 16px; display: flex; gap: 12px;">
      <el-input
        v-model="searchText"
        placeholder="搜索任务..."
        :prefix-icon="'Search'"
        clearable
        style="width: 240px"
        @input="onSearch"
      />
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable style="width: 140px" @change="onFilterChange">
        <el-option label="待处理" value="pending" />
        <el-option label="进行中" value="in_progress" />
        <el-option label="已完成" value="completed" />
        <el-option label="已取消" value="cancelled" />
      </el-select>
    </div>

    <LoadingState v-if="taskStore.isLoading" />

    <KanbanBoard
      v-else-if="taskStore.tasks.length"
      :tasks="taskStore.tasks"
      @task-click="openEditDialog"
    />

    <div v-else class="empty-state">
      <el-icon :size="48"><FolderOpened /></el-icon>
      <p>还没有任务，去对话界面创建第一个吧</p>
      <el-button type="primary" @click="$router.push('/chat')">前往对话</el-button>
    </div>

    <TaskEditDialog
      v-model="dialogVisible"
      :task="editingTask"
      :loading="saving"
      @save="handleSave"
      @delete="handleDelete"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useTaskStore } from '../stores/taskStore'
import KanbanBoard from '../components/kanban/KanbanBoard.vue'
import TaskEditDialog from '../components/kanban/TaskEditDialog.vue'
import LoadingState from '../components/common/LoadingState.vue'

const taskStore = useTaskStore()

const dialogVisible = ref(false)
const editingTask = ref(null)
const saving = ref(false)
const searchText = ref('')
const filterStatus = ref(null)

onMounted(() => {
  taskStore.fetchTasks()
})

function openNewDialog() {
  editingTask.value = null
  dialogVisible.value = true
}

function openEditDialog(task) {
  editingTask.value = task
  dialogVisible.value = true
}

async function handleSave(data) {
  saving.value = true
  try {
    if (editingTask.value) {
      await taskStore.updateTask(editingTask.value.id, data)
    } else {
      await taskStore.createTask(data)
    }
    dialogVisible.value = false
  } finally {
    saving.value = false
  }
}

async function handleDelete(id) {
  saving.value = true
  try {
    await taskStore.deleteTask(id)
    dialogVisible.value = false
  } finally {
    saving.value = false
  }
}

function onSearch() {
  taskStore.setFilters({ search: searchText.value || null })
  taskStore.fetchTasks()
}

function onFilterChange(val) {
  taskStore.setFilters({ status: val || null })
  taskStore.fetchTasks()
}
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
</style>
