<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'

const { t, currentLocale } = useI18n()

const demand = ref([])
const loading = ref(true)
const loadError = ref(null)

const budget = ref(0)
// Editable rows derived from the recommendation: { sku, quantity, selected }
const rows = ref([])

const submitting = ref(false)
const submitError = ref(null)
const placedOrder = ref(null)

const usd = (value) =>
  Number(value || 0).toLocaleString('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 })

const usd2 = (value) =>
  Number(value || 0).toLocaleString('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: 2, maximumFractionDigits: 2 })

const formatDate = (value) => {
  const d = new Date(value)
  if (isNaN(d.getTime())) return value || ''
  return d.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
    year: 'numeric', month: 'short', day: 'numeric'
  })
}

const bySku = computed(() => {
  const map = {}
  for (const item of demand.value) map[item.item_sku] = item
  return map
})

const fullCoverageCost = computed(() =>
  demand.value.reduce((sum, i) => sum + i.forecasted_demand * i.unit_cost, 0)
)

const sliderMax = computed(() => Math.max(1000, Math.ceil(fullCoverageCost.value / 1000) * 1000))

const growth = (i) => i.forecasted_demand - i.current_demand
const growthPct = (i) => (i.current_demand > 0 ? growth(i) / i.current_demand : 0)

const ranked = computed(() => {
  const positive = demand.value.filter(i => growth(i) > 0)
  const rest = demand.value.filter(i => growth(i) <= 0)
  const cmp = (a, b) => growth(b) - growth(a) || growthPct(b) - growthPct(a)
  return [...positive.sort(cmp), ...rest.sort(cmp)]
})

const recommendation = computed(() => {
  let remaining = budget.value
  const result = []
  for (const item of ranked.value) {
    if (item.unit_cost <= 0) continue
    const desired = item.forecasted_demand
    let qty = desired
    if (qty * item.unit_cost > remaining) qty = Math.floor(remaining / item.unit_cost)
    if (qty <= 0) continue
    remaining -= qty * item.unit_cost
    result.push({ sku: item.item_sku, quantity: qty, selected: true })
  }
  return result
})

// Recommendation re-runs whenever budget (or data) changes; manual edits are dropped.
watch([budget, demand], () => {
  rows.value = recommendation.value.map(r => ({ ...r }))
}, { immediate: true })

const lineTotal = (row) => row.quantity * bySku.value[row.sku].unit_cost

const selectedRows = computed(() => rows.value.filter(r => r.selected && r.quantity > 0))
const spent = computed(() => selectedRows.value.reduce((s, r) => s + lineTotal(r), 0))
const remainingBudget = computed(() => budget.value - spent.value)
const overBudget = computed(() => spent.value > budget.value)
const totalQuantity = computed(() => selectedRows.value.reduce((s, r) => s + r.quantity, 0))
const orderLeadTime = computed(() =>
  selectedRows.value.reduce((m, r) => Math.max(m, bySku.value[r.sku].lead_time_days || 0), 0)
)

const coveragePct = computed(() => {
  const totalForecast = demand.value.reduce((s, i) => s + i.forecasted_demand, 0)
  if (totalForecast <= 0) return 0
  const covered = selectedRows.value.reduce(
    (s, r) => s + Math.min(r.quantity, bySku.value[r.sku].forecasted_demand), 0)
  return (covered / totalForecast) * 100
})

const canSubmit = computed(() =>
  !submitting.value && selectedRows.value.length > 0 && totalQuantity.value > 0 && !overBudget.value
)

// Max units this row may hold without pushing selected spend above the budget
const maxQtyFor = (row) => {
  const unit = bySku.value[row.sku].unit_cost
  const others = selectedRows.value
    .filter(r => r.sku !== row.sku)
    .reduce((s, r) => s + lineTotal(r), 0)
  return Math.max(0, Math.floor((budget.value - others) / unit))
}

const onQtyInput = (row, event) => {
  let value = Math.floor(Number(event.target.value))
  if (!Number.isFinite(value) || value < 0) value = 0
  value = Math.min(value, maxQtyFor(row))
  row.quantity = value
  event.target.value = value
}

const onToggle = (row, event) => {
  row.selected = event.target.checked
  if (row.selected) row.quantity = Math.min(row.quantity, maxQtyFor(row))
}

const placeOrder = async () => {
  if (!canSubmit.value) return
  submitting.value = true
  submitError.value = null
  placedOrder.value = null
  try {
    const order = await api.createRestockingOrder({
      budget: budget.value,
      items: selectedRows.value.map(r => ({ item_sku: r.sku, quantity: r.quantity }))
    })
    placedOrder.value = order
    rows.value = recommendation.value.map(r => ({ ...r }))
  } catch (err) {
    const detail = err?.response?.data?.detail
    submitError.value = typeof detail === 'string'
      ? detail
      : Array.isArray(detail) ? detail.map(d => d.msg).join('; ') : t('restocking.orderFailed')
  } finally {
    submitting.value = false
  }
}

const loadDemand = async () => {
  loading.value = true
  loadError.value = null
  try {
    const data = await api.getDemandForecasts()
    demand.value = data
    const max = Math.max(1000, Math.ceil(data.reduce((s, i) => s + i.forecasted_demand * i.unit_cost, 0) / 1000) * 1000)
    budget.value = Math.round((max * 0.4) / 500) * 500
  } catch (err) {
    loadError.value = t('restocking.loadFailed') + ': ' + err.message
    console.error(err)
  } finally {
    loading.value = false
  }
}

onMounted(loadDemand)
</script>

<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="loadError" class="error">{{ loadError }}</div>
    <div v-else>
      <div class="card budget-card">
        <label class="budget-label" for="budget-slider">{{ t('restocking.budgetLabel') }}</label>
        <div class="budget-value">{{ usd(budget) }}</div>
        <input
          id="budget-slider"
          v-model.number="budget"
          class="budget-slider"
          type="range"
          min="0"
          :max="sliderMax"
          step="500"
        />
        <div class="slider-scale">
          <span>{{ usd(0) }}</span>
          <span>{{ usd(sliderMax) }}</span>
        </div>
      </div>

      <div class="stats-grid summary-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value summary-value">{{ usd(budget) }}</div>
        </div>
        <div :class="['stat-card', { danger: overBudget }]">
          <div class="stat-label">{{ t('restocking.spent') }}</div>
          <div class="stat-value summary-value">{{ usd(spent) }}</div>
        </div>
        <div :class="['stat-card', overBudget ? 'danger' : 'success']">
          <div class="stat-label">{{ overBudget ? t('restocking.overBudget') : t('restocking.remaining') }}</div>
          <div class="stat-value summary-value">{{ usd(remainingBudget) }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.coverage') }}</div>
          <div class="stat-value summary-value">{{ coveragePct.toFixed(1) }}%</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.selectedItems') }}</div>
          <div class="stat-value summary-value">{{ selectedRows.length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.leadTime') }}</div>
          <div class="stat-value summary-value">{{ t('restocking.days', { count: orderLeadTime }) }}</div>
        </div>
      </div>

      <div v-if="placedOrder" class="success-message" role="status">
        {{ t('restocking.orderPlaced', { id: placedOrder.id, date: formatDate(placedOrder.expected_delivery_date) }) }}
        <router-link to="/orders">{{ t('restocking.viewOrders') }}</router-link>
      </div>
      <div v-if="submitError" class="error" role="alert">{{ submitError }}</div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommended') }}</h3>
          <button class="place-order" type="button" :disabled="!canSubmit" @click="placeOrder">
            {{ submitting ? t('restocking.submitting') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="rows.length === 0" class="empty">{{ t('restocking.noRecommendations') }}</div>
        <div v-else class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.select') }}</th>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.item') }}</th>
                <th>{{ t('restocking.table.category') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.leadTime') }}</th>
                <th class="num">{{ t('restocking.table.forecast') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.lineTotal') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in rows" :key="row.sku" :class="{ deselected: !row.selected }">
                <td>
                  <input
                    type="checkbox"
                    :checked="row.selected"
                    :aria-label="row.sku"
                    @change="onToggle(row, $event)"
                  />
                </td>
                <td><strong>{{ row.sku }}</strong></td>
                <td>{{ bySku[row.sku].item_name }}</td>
                <td>{{ bySku[row.sku].category }}</td>
                <td>
                  <span :class="['badge', bySku[row.sku].trend]">
                    {{ t(`trends.${bySku[row.sku].trend}`) }}
                  </span>
                </td>
                <td class="num">{{ usd2(bySku[row.sku].unit_cost) }}</td>
                <td class="num">{{ t('restocking.days', { count: bySku[row.sku].lead_time_days }) }}</td>
                <td class="num">{{ bySku[row.sku].forecasted_demand }}</td>
                <td class="num">
                  <input
                    class="qty-input"
                    type="number"
                    min="0"
                    step="1"
                    :value="row.quantity"
                    :disabled="!row.selected"
                    :aria-label="`${row.sku} ${t('restocking.table.quantity')}`"
                    @change="onQtyInput(row, $event)"
                  />
                </td>
                <td class="num"><strong>{{ usd2(lineTotal(row)) }}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.budget-card {
  padding: 1.5rem;
}

.budget-label {
  display: block;
  color: var(--text-muted);
  font-size: 0.875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.budget-value {
  font-size: 3rem;
  font-weight: 700;
  color: var(--text);
  letter-spacing: -0.025em;
  margin: 0.25rem 0 1rem;
}

.budget-slider {
  width: 100%;
  accent-color: #2563eb;
}

.slider-scale {
  display: flex;
  justify-content: space-between;
  color: var(--text-muted);
  font-size: 0.813rem;
  margin-top: 0.25rem;
}

.summary-grid {
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
}

.summary-value {
  font-size: 1.5rem;
}

.success-message {
  background: var(--success-soft);
  border: 1px solid var(--success-soft);
  color: var(--success-text);
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1.25rem;
  font-size: 0.938rem;
}

.success-message a {
  margin-left: 0.5rem;
  color: var(--accent);
  font-weight: 600;
}

.place-order {
  background: #2563eb;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 0.625rem 1.25rem;
  font-size: 0.938rem;
  font-weight: 600;
  cursor: pointer;
}

.place-order:hover:not(:disabled) {
  background: #1d4ed8;
}

.place-order:disabled {
  background: var(--border-strong);
  cursor: not-allowed;
}

.num {
  text-align: right;
}

.qty-input {
  width: 6rem;
  padding: 0.25rem 0.5rem;
  border: 1px solid var(--border-strong);
  border-radius: 6px;
  text-align: right;
  font-size: 0.875rem;
}

.qty-input:disabled {
  background: var(--surface-hover);
  color: var(--text-muted);
}

tr.deselected td {
  color: var(--text-muted);
}

.empty {
  padding: 2rem;
  text-align: center;
  color: var(--text-muted);
}
</style>
