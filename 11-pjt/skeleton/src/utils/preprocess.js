// F1101 · F1102 — 데이터 구조 정의와 전처리
//
// TODO [F1101] 고른 데이터셋의 dataset/<데이터셋명>/README.md 를 보고 필드 역할을 정리한다. (README.md 에도 작성)
//   식별 :
//   분류 :          (분류 필드가 없으면 수치 필드를 구간으로 나눠 분류 기준을 직접 정한다)
//   시간 :
//   지표 :

// 한 줄 = JSON 객체 1개 → 객체 배열
export function parseJsonl(text) {
  // TODO [F1102] JSONL 문자열을 객체 배열로 바꾼다. 
  // 빈 줄·형식이 깨진 줄이 있어도 나머지는 읽는다.
  return text
    .split('\n')
    .filter((line) => line.trim() !== '')
    .map((line) => {                       
      try {
        return JSON.parse(line)
      } catch (error) {
        console.warn('파싱 실패:', line)
        return null
      }
    })
    .filter((row) => row !== null)                   
}

// 원본 객체 배열 → 화면에서 쓸 항목 배열
// 값이 비어 있는지 검사 (inspect.js에서 옮겨 옴)
function isMissing(value) {
  if (value === null || value === undefined) return true
  if (typeof value === 'string' && value.trim() === '') return true
  return false
}

// 숫자이면서 0보다 큰지 검사
function isPositiveNumber(value) {
  return typeof value === 'number' && value > 0
}

// 필수 필드가 비어 있거나 값이 말이 안 되는 행인지 검사
function isValidRow(row) {
  if (isMissing(row.property_type) || isMissing(row.location_simple)) return false
  if (!isPositiveNumber(row.price_krw) || !isPositiveNumber(row.area_sq_meters)) return false
  if (row.construction_year > row.transaction_year) return false
  return true
}

// 원본 객체 배열 → 화면에서 쓸 항목 배열
export function preprocess(rows) {
  return rows
    .filter(isValidRow)
    .map((row, index) => {
      const parts = row.location_simple.split(' ')
      const isLand = row.property_type === '토지'

      return {
        id: index + 1,
        ...row,
        province: parts[0],
        district: parts.slice(0, 2).join(' '),
        pricePerSqm: Math.round(row.price_krw / row.area_sq_meters / 10000), // 만원/㎡
        ageGroup: isLand ? null : Math.floor(row.building_age_at_transaction / 10) * 10,
      }
    })
}
