<template>
  <el-dialog
    v-model="visible"
    :title="isNew ? '新建任务' : '编辑任务'"
    width="500px"
    @close="handleClose"
  >
    <el-form :model="form" label-width="100px">
      <el-form-item label="任务名称" required>
        <el-input v-model="form.name" />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="3" />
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
            <el-input-number v-model="form.estimated_duration" :min="5" :max="480" :step="15" style="width: 100%" />
            <span style="margin-left: 4px; font-size: 12px; color: #666">分钟</span>
          </el-form-item>
        </el-col>
      </el-row>
      <el-form-item label="状态">
        <el-select v-model="form.status" style="width: 100%">
          <el-option value="pending" label="待处理" />
          <el-option value="in_progress" label="进行中" />
          <el-option value="completed" label="已完成" />
          <el-option value="cancelled" label="已取消" />
        </el-select>
      </el-form-item>
      <el-form-item label="标签">
        <el-select v-model="form.labels" multiple filterable allow-create placeholder="添加标签" style="width: 100%">
          <el-option label="工作" value="work" />
          <el-option label="个人" value="personal" />
          <el-option label="学习" value="study" />
          <el-option label="健康" value="health" />
        </el-select>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button v-if="!isNew" type="danger" @click="handleDelete" :loading="loading">
        删除
      </el-button>
      <el-button type="primary" @click="handleSave" :loading="loading">
        {{ isNew ? '创建' : '保存' }}
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'

const props = defineProps({
  modelValue: { type: Boolean, default: false },
  task: { type: Object, default: null },
  loading: { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue', 'save', 'delete'])

const visible = ref(props.modelValue)
const isNew = ref(true)

watch(() => props.modelValue, (val) => { visible.value = val })
watch(visible, (val) => { emit('update:modelValue', val) })

const form = reactive({
  name: '',
  description: '',
  deadline: null,
  estimated_duration: 60,
  priority: 3,
  status: 'pending',
  labels: [],
})

const deadlinePicker = reactive({ value: null })

watch(() => props.task, (t) => {
  if (t) {
    isNew.value = false
    form.name = t.name || ''
    form.description = t.description || ''
    form.deadline = t.deadline
    deadlinePicker.value = t.deadline
    form.estimated_duration = t.estimated_duration || 60
    form.priority = t.priority || 3
    form.status = t.status || 'pending'
    form.labels = [...(t.labels || [])]
  } else {
    isNew.value = true
    form.name = ''
    form.description = ''
    form.deadline = null
    deadlinePicker.value = null
    form.estimated_duration = 60
    form.priority = 3
    form.status = 'pending'
    form.labels = []
  }
}, { immediate: true })

watch(deadlinePicker, (val) => { form.deadline = val || null })

function handleSave() {
  emit('save', { ...form })
}

function handleDelete() {
  emit('delete', props.task?.id)
}

function handleClose() {
  visible.value = false
}
</script>
