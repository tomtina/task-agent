<template>
  <div class="settings-view">
    <h2>设置</h2>

    <el-card style="max-width: 640px; margin-bottom: 16px;">
      <template #header>大模型配置</template>
      <el-form label-width="100px" :model="llmForm" @submit.prevent>
        <el-form-item label="模型服务商">
          <el-select v-model="llmForm.provider" style="width: 100%">
            <el-option label="DeepSeek" value="deepseek" />
            <el-option label="Anthropic Claude" value="anthropic" />
            <el-option label="OpenAI" value="openai" />
            <el-option label="本地模型 (Ollama/vLLM)" value="local" />
          </el-select>
        </el-form-item>

        <el-form-item label="API Key" v-if="llmForm.provider !== 'local'">
          <el-input
            v-model="llmForm.api_key"
            type="password"
            show-password
            placeholder="输入 API Key"
          />
        </el-form-item>

        <el-form-item label="模型名称">
          <el-input v-model="llmForm.model" :placeholder="modelPlaceholder" />
        </el-form-item>

        <el-form-item label="API 地址" v-if="llmForm.provider === 'local' || llmForm.provider === 'deepseek'">
          <el-input v-model="llmForm.base_url" :placeholder="baseUrlPlaceholder" />
        </el-form-item>

        <el-form-item label="温度 (Temperature)">
          <el-slider v-model="llmForm.temperature" :min="0" :max="2" :step="0.1" show-input style="width: 100%" />
        </el-form-item>

        <el-form-item>
          <el-button @click="handleTestLLM" :loading="testing">
            <el-icon><Connection /></el-icon> 测试连接
          </el-button>
          <el-button type="primary" @click="handleSaveLLM" :loading="savingLLM">
            保存配置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="max-width: 640px; margin-bottom: 16px;">
      <template #header>工作时间设置</template>
      <el-form label-width="140px" :model="form" @submit.prevent>
        <el-form-item label="工作开始时间">
          <el-time-picker v-model="form.workStart" format="HH:mm" value-format="HH:mm" />
        </el-form-item>
        <el-form-item label="工作结束时间">
          <el-time-picker v-model="form.workEnd" format="HH:mm" value-format="HH:mm" />
        </el-form-item>
        <el-form-item label="休息时间(分钟)">
          <el-input-number v-model="form.breakMinutes" :min="0" :max="120" :step="5" />
        </el-form-item>
        <el-form-item label="工作日">
          <el-checkbox-group v-model="form.workingDays">
            <el-checkbox :value="0">周一</el-checkbox>
            <el-checkbox :value="1">周二</el-checkbox>
            <el-checkbox :value="2">周三</el-checkbox>
            <el-checkbox :value="3">周四</el-checkbox>
            <el-checkbox :value="4">周五</el-checkbox>
            <el-checkbox :value="5">周六</el-checkbox>
            <el-checkbox :value="6">周日</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSave" :loading="saving">保存设置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="max-width: 640px;">
      <template #header>关于</template>
      <p>个人任务管理 AI Agent v1.0</p>
      <p style="color: #909399; font-size: 13px;">
        基于 LangChain + FastAPI + Vue3 构建的轻量级任务管理工具。
        支持自然语言录入、智能拆解、自动排期、进度复盘。
      </p>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useConfigStore } from '../stores/configStore'
import { ElMessage } from 'element-plus'

const configStore = useConfigStore()
const saving = ref(false)
const savingLLM = ref(false)
const testing = ref(false)

const form = reactive({
  workStart: '09:00',
  workEnd: '18:00',
  breakMinutes: 30,
  workingDays: [0, 1, 2, 3, 4],
})

const llmForm = reactive({
  provider: 'deepseek',
  api_key: '',
  model: '',
  base_url: '',
  temperature: 0.1,
})

const modelPlaceholder = computed(() => {
  const defaults = {
    deepseek: 'deepseek-chat',
    anthropic: 'claude-sonnet-4-20250514',
    openai: 'gpt-4o',
    local: 'qwen2.5:7b',
  }
  return defaults[llmForm.provider] || ''
})

const baseUrlPlaceholder = computed(() => {
  const defaults = {
    deepseek: 'https://api.deepseek.com/v1',
    local: 'http://localhost:11434/v1',
  }
  return defaults[llmForm.provider] || ''
})

onMounted(async () => {
  await configStore.fetchConfig()
  form.workStart = configStore.workingHoursStart
  form.workEnd = configStore.workingHoursEnd
  form.breakMinutes = configStore.breakTimeMinutes
  form.workingDays = [...configStore.workingDays]

  llmForm.provider = configStore.llm.provider || 'deepseek'
  llmForm.api_key = configStore.llm.api_key || ''
  llmForm.model = configStore.llm.model || ''
  llmForm.base_url = configStore.llm.base_url || ''
  llmForm.temperature = configStore.llm.temperature ?? 0.1
})

async function handleSave() {
  saving.value = true
  try {
    await configStore.updateConfig('working_hours_start', JSON.stringify(form.workStart))
    await configStore.updateConfig('working_hours_end', JSON.stringify(form.workEnd))
    await configStore.updateConfig('break_time_minutes', JSON.stringify(form.breakMinutes))
    await configStore.updateConfig('preferred_working_days', JSON.stringify(form.workingDays))
    ElMessage.success('工作时间设置已保存')
  } catch {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

async function handleSaveLLM() {
  savingLLM.value = true
  try {
    const result = await configStore.saveLLMConfig({
      provider: llmForm.provider,
      api_key: llmForm.api_key,
      model: llmForm.model,
      base_url: llmForm.base_url,
      temperature: llmForm.temperature,
    })
    if (result.agent_reloaded) {
      ElMessage.success('模型配置已保存，Agent 已重新加载')
    } else {
      ElMessage.error('Agent 重载失败: ' + (result.message || '未知错误'))
    }
  } catch (e) {
    ElMessage.error('保存失败: ' + (e.response?.data?.detail || e.message))
  } finally {
    savingLLM.value = false
  }
}

async function handleTestLLM() {
  testing.value = true
  try {
    await configStore.testLLMConnection({
      provider: llmForm.provider,
      api_key: llmForm.api_key,
      model: llmForm.model,
      base_url: llmForm.base_url,
      temperature: llmForm.temperature,
    })
    ElMessage.success('连接测试成功！')
  } catch (e) {
    ElMessage.error('连接测试失败: ' + (e.response?.data?.detail || e.message))
  } finally {
    testing.value = false
  }
}
</script>

<style scoped>
.settings-view {
  max-width: 680px;
}
.settings-view h2 {
  margin-bottom: 20px;
}
</style>
