<template>
  <div class="confirm-card">
    <div class="confirm-header">
      <el-icon color="#409eff"><DocumentChecked /></el-icon>
      <span>请确认任务信息</span>
    </div>

    <el-form :model="form" label-width="100px" size="small">
      <el-form-item label="任务名称" required>
        <el-input v-model="form.name" />
      </el-form-item>

      <el-form-item label="任务描述">
        <el-input v-model="form.description" type="textarea" :rows="2" />
      </el-form-item>

      <el-form-item label="截止时间">
        <el-date-picker
          v-model="deadlinePicker"
          type="datetime"
          placeholder="选择截止时间"
          format="YYYY-MM-DD HH:mm"
          value-format="YYYY-MM-DDTHH:mm:ss"
          style="width: 100%"
        />
      </el-form-item>

      <el-row :gutter="12">
        <el-col :span="12">
          <el-form-item label="优先级" label-width="60px">
            <el-select v-model="form.priority" style="width: 100%">
              <el-option :value="5" label="P5 紧急" />
              <el-option :value="4" label="P4 高" />
              <el-option :value="3" label="P3 中" />
              <el-option :value="2" label="P2 低" />
              <el-option :value="1" label="P1 暂缓" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="12">
          <el-form-item label="耗时" label-width="40px">
            <el-input-number
              v-model="form.estimated_duration"
              :min="5"
              :max="480"
              :step="15"
              style="width: 100%"
            />
            <span style="margin-left: 4px; font-size: 12px; color: #909399;">分钟</span>
          </el-form-item>
        </el-col>
      </el-row>

      <el-form-item label="标签">
        <el-select
          v-model="form.labels"
          multiple
          filterable
          allow-create
          placeholder="添加标签"
          style="width: 100%"
        >
          <el-option label="工作" value="work" />
          <el-option label="个人" value="personal" />
          <el-option label="学习" value="study" />
          <el-option label="健康" value="health" />
          <el-option label="杂务" value="errand" />
        </el-select>
      </el-form-item>
    </el-form>

    <!-- Confidence notes -->
    <div v-if="data.confidence_notes?.length" class="confidence-notes">
      <el-alert
        v-for="(note, i) in data.confidence_notes"
        :key="i"
        :title="note"
        type="info"
        :closable="false"
        style="margin-bottom: 4px;"
      />
    </div>

    <div class="confirm-actions">
      <el-button @click="$emit('reject')" :disabled="disabled">取消</el-button>
      <el-button type="primary" @click="handleConfirm" :disabled="disabled">
        确认并创建任务
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { reactive, watch } from 'vue'

const props = defineProps({
  data: { type: Object, required: true },
  disabled: { type: Boolean, default: false },
})

const emit = defineEmits(['confirm', 'reject'])

const form = reactive({
  name: '',
  description: '',
  deadline: null,
  estimated_duration: 60,
  priority: 3,
  labels: [],
})

const deadlinePicker = reactive({ value: null })

watch(() => props.data, (d) => {
  form.name = d.name || ''
  form.description = d.description || ''
  form.deadline = d.deadline
  deadlinePicker.value = d.deadline
  form.estimated_duration = d.estimated_duration || 60
  form.priority = d.priority || 3
  form.labels = [...(d.labels || [])]
}, { immediate: true })

watch(deadlinePicker, (val) => {
  form.deadline = val || null
})

function handleConfirm() {
  emit('confirm', { ...form })
}
</script>

<style scoped>
.confirm-card {
  background: #fff;
  border: 1px solid #409eff;
  border-radius: 12px;
  padding: 16px;
  margin: 8px 0;
  max-width: 480px;
}

.confirm-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  margin-bottom: 16px;
  color: #409eff;
}

.confidence-notes {
  margin: 8px 0;
}

.confirm-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 12px;
}
</style>
