import fs from 'fs'
import { parseJsonl, preprocess } from '../src/utils/preprocess.js'
import { groupBy, mean, median } from '../src/components/charts/aggregate.js'

const text = fs.readFileSync('public/data/real_estate.jsonl', 'utf-8')
const rows = parseJsonl(text)

// 1. 실제 파일
console.log('전체 행 수:', rows.length)

// 2. 일부러 망가뜨린 입력
// const broken = '{"a": 1}\n\n{깨진 줄\n{"a": 2}\n'
// console.log(parseJsonl(broken))

// ===== 점검 1. 범주값 =====
function countValues(rows, field) {
  const counts = {}
  for (const row of rows) {
    const value = row[field]
    // TODO: counts[value]를 1 증가시키기 (처음이면 0에서 시작)
    if (counts[value] === undefined) {
        counts[value] = 0
    }
    counts[value]++

    // counts[value] = (counts[value] ?? 0) + 1
    }
  return counts
}

console.log(countValues(rows, 'property_type'))

// ===== 점검 1-2. location_simple =====
const locationCounts = countValues(rows, 'location_simple')
console.log('location_simple 고유값 개수:', Object.keys(locationCounts).length)
console.log(locationCounts)

// ===== 점검 2. 시/도 =====
const withProvince = rows.map((row) => ({
  ...row,
  province: row.location_simple.split(' ')[0],
}))
console.log(countValues(withProvince, 'province'))

// ===== 점검 3. 결측값 =====
function isMissing(value) {
  if (value === null || value === undefined) return true
  if (typeof value === 'string' && value.trim() === '') return true
  return false
}

const fields = Object.keys(rows[0])
for (const field of fields) {
  const missingCount = rows.filter((row) => isMissing(row[field])).length
  const ratio = ((missingCount / rows.length) * 100).toFixed(2)
  console.log(field, missingCount, `${ratio}%`)
}

// ===== 점검 4. 고유 여부 =====
const uniqueLocations = new Set(rows.map((row) => row.location))
console.log('location 고유값:', uniqueLocations.size, '/', rows.length)

// ===== 점검 5. 수치 범위 =====
const numericFields = [
  'price_krw',
  'area_sq_meters',
  'construction_year',
  'transaction_year',
  'market_growth_rate',
  'building_age_at_transaction',
  'label',
]

for (const field of numericFields) {
  const values = rows.map((row) => row[field])
  const nonNumber = values.filter((v) => typeof v !== 'number').length
  const min = Math.min(...values)
  const max = Math.max(...values)
  console.log(field, { nonNumber, min, max })
}

// ===== 점검 6. 논리 오류와 파생 필드 =====
// 6-1. 준공 연도가 거래 연도보다 늦은 행
const futureBuilt = rows.filter(
  (row) => row.construction_year > row.transaction_year,
).length

// 6-2. 연식이 공식과 다른 행
const ageMismatch = rows.filter(
  (row) => row.building_age_at_transaction !== row.transaction_year - row.construction_year,
).length

// 6-3. label이 price_krw / 1억과 0.01 넘게 차이 나는 행
const labelMismatch = rows.filter(
  (row) => Math.abs(row.label - row.price_krw / 100000000) > 0.01,
).length

// 6-4. location_simple이 location에서 시작하지 않는 행
const locationMismatch = rows.filter(
  (row) => !row.location.startsWith(row.location_simple),
).length

console.log({ futureBuilt, ageMismatch, labelMismatch, locationMismatch })

// ===== 점검 6-5. 토지의 준공 연도 =====
const lands = rows.filter((row) => row.property_type === '토지')
console.log(lands.slice(0, 3))   // 토지 3건 직접 보기

// ===== 점검 7. IQR 이상치 =====
function getIqr(values) {
  const sorted = [...values].sort((a, b) => a - b)
  const q1 = sorted[Math.floor(sorted.length * 0.25)]
  const q3 = sorted[Math.floor(sorted.length * 0.75)]
  const iqr = q3 - q1
  const lower = q1 - 1.5 * iqr
  const upper = q3 + 1.5 * iqr
  const outliers = values.filter((v) => v < lower || v > upper).length
  return { q1, q3, lower, upper, outliers }
}

// 7-1. 전체 기준
console.log('--- 전체 기준 ---')
for (const field of ['label', 'area_sq_meters']) {
  console.log(field, getIqr(rows.map((row) => row[field])))
}

// 7-2. 유형별 기준 (가격)
console.log('--- 유형별 기준 (label) ---')
const types = Object.keys(countValues(rows, 'property_type'))
for (const type of types) {
  const prices = rows
    .filter((row) => row.property_type === type)
    .map((row) => row.label)
  const { outliers } = getIqr(prices)
  console.log(type, `이상치 ${outliers}건 / ${prices.length}건`)
}

const villaPrices = rows.filter((r) => r.property_type === '빌라').map((r) => r.label)
const { upper } = getIqr(villaPrices)
const villaOutliers = rows
  .filter((r) => r.property_type === '빌라' && r.label > upper)
  .map((r) => ({ ...r, province: r.location_simple.split(' ')[0] }))
console.log(countValues(villaOutliers, 'province'))


// ===== 전처리 결과 확인 =====
const items = preprocess(rows)
console.log('전처리 후:', items.length)
console.log(items[0])
console.log('district 개수:', Object.keys(countValues(items, 'district')).length)

// ===== 집계 함수 테스트 =====
console.log(median([1, 2, 3]))         // 2
console.log(median([1, 2, 3, 4]))      // 2.5
console.log(median([1, 2, 3, 4, 5]))   // 3
console.log(mean([1, 2, 3, 4]))        // 2.5

const byProvince = groupBy(items, 'province')
console.log(Object.keys(byProvince).length)   // 17
console.log(byProvince['서울'].length)         // 1824
